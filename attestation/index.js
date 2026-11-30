// Optional RFC-0001 attestation projection. Not a W3C VC implementation.
import * as bbs from '@digitalbazaar/bbs-signatures';
import {sign, verify} from 'node:crypto';

const suite = 'BLS12-381-SHA-256';
const format = 'cep-calibration-bbs-v0.1';
const enc = value => new TextEncoder().encode(JSON.stringify(value));
const header = enc([format, suite, '@digitalbazaar/bbs-signatures@3.0.0']);
const publicFields = ['issuer', 'subject', 'construct_ref', 'rubric', 'scope',
  'scale_id', 'scale_revision', 'method', 'window', 'proficiency',
  'interval', 'coverage', 'disposition', 'limitations'];
const fields = [...publicFields, 'input_commitment', 'private_note'];
const message = (key, value) => enc([key, value]);

function validateScalar(value) {
  return (typeof value === 'string' && value.length > 0) ||
    (typeof value === 'number' && Number.isFinite(value));
}
function presentationHeader({challenge, audience}) {
  if (typeof challenge !== 'string' || challenge.length === 0 ||
      typeof audience !== 'string' || audience.length === 0) {
    throw new Error('Verifier challenge and audience required');
  }
  return enc([format, challenge, audience]);
}
function claimsFromReport(report, {issuer, subject, privateNote = 'not supplied'}) {
  if (!['calibrated', 'qualified'].includes(report.disposition)) {
    throw new Error('Report has no supported proficiency attestation');
  }
  const estimate = report.estimates.find(e => e.kind === 'proficiency' && e.identity === subject);
  if (!estimate || !Number.isFinite(estimate.value)) throw new Error('Unknown proficiency subject');
  const s = report.specification;
  const result = {
    issuer, subject, construct_ref: s.construct_ref, rubric: s.rubric,
    scope: JSON.stringify([s.target_population, s.observed_population, s.assignment]),
    scale_id: s.scale_id, scale_revision: s.scale_revision, method: report.estimator,
    window: s.window, proficiency: estimate.value,
    interval: estimate.interval_95 ? JSON.stringify(estimate.interval_95) : 'unavailable',
    coverage: JSON.stringify([report.eligible, report.excluded]),
    disposition: report.disposition,
    limitations: JSON.stringify([report.uncertainty_method, report.limitations]),
    input_commitment: report.input_sha256, private_note: privateNote,
  };
  if (!fields.every(key => validateScalar(result[key]))) throw new Error('Incomplete claim');
  return result;
}

export async function generateIssuerKey() {
  return bbs.generateKeyPair({ciphersuite: suite});
}

// The issuer accepts and reviews the report before invoking this function.
// Authentication is of the statement, not a proof of statistical adequacy.
export async function issue(report, options, {secretKey, publicKey}) {
  const claims = claimsFromReport(report, options);
  const messages = fields.map(key => message(key, claims[key]));
  const signature = await bbs.sign({secretKey, publicKey, header, messages, ciphersuite: suite});
  return {format, claims, signature: Buffer.from(signature).toString('base64')};
}

export async function present(credential, publicKey, challenge, {discloseCommitment = false} = {}) {
  if (credential.format !== format) throw new Error('Unknown credential format');
  if (!fields.every(key => validateScalar(credential.claims[key]))) throw new Error('Invalid claims');
  const disclosedMessageIndexes = fields.map((_, i) => i).filter(i =>
    i < publicFields.length || (discloseCommitment && fields[i] === 'input_commitment'));
  const messages = fields.map(key => message(key, credential.claims[key]));
  const proof = await bbs.deriveProof({
    publicKey, signature: Buffer.from(credential.signature, 'base64'), header, messages,
    presentationHeader: presentationHeader(challenge), disclosedMessageIndexes, ciphersuite: suite,
  });
  return {format, disclosed: disclosedMessageIndexes.map(i => [i, credential.claims[fields[i]]]),
    proof: Buffer.from(proof).toString('base64')};
}

// The verifier supplies the trusted key, expected issuer and its own challenge.
// Never trust a public key supplied by a holder.
export async function verifyPresentation(presentation, {publicKey, issuer, challenge, audience}) {
  try {
    if (presentation.format !== format || !Array.isArray(presentation.disclosed) ||
        !validateScalar(issuer) || typeof presentation.proof !== 'string') return false;
    const entries = presentation.disclosed;
    if (!entries.every(e => Array.isArray(e) && e.length === 2 &&
        Number.isInteger(e[0]) && e[0] >= 0 && e[0] < fields.length &&
        validateScalar(e[1]))) return false;
    const indexes = entries.map(e => e[0]);
    if (indexes.some((i, n) => n > 0 && i <= indexes[n-1])) return false;
    if (!publicFields.every((_, i) => indexes.includes(i))) return false;
    if (entries.find(e => e[0] === 0)[1] !== issuer) return false;
    if (indexes.includes(fields.indexOf('private_note'))) return false;
    return await bbs.verifyProof({
      publicKey, proof: Buffer.from(presentation.proof, 'base64'), header,
      presentationHeader: presentationHeader({challenge, audience}),
      disclosedMessages: entries.map(([i, value]) => message(fields[i], value)),
      disclosedMessageIndexes: indexes, ciphersuite: suite,
    });
  } catch {
    return false;
  }
}

export function disclosedClaims(presentation) {
  return Object.fromEntries(presentation.disclosed.map(([i, value]) => [fields[i], value]));
}

// Conventional signed report, exact byte representation (not a ZKP).
export function signReport(reportBytes, privateKey) {
  return sign(null, Buffer.from(reportBytes), privateKey).toString('base64');
}
export function verifyReport(reportBytes, signature, trustedPublicKey) {
  try {
    return verify(null, Buffer.from(reportBytes), trustedPublicKey, Buffer.from(signature, 'base64'));
  } catch {
    return false;
  }
}
