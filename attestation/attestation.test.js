import test from 'node:test';
import assert from 'node:assert/strict';
import {generateKeyPairSync} from 'node:crypto';
import {generateIssuerKey, issue, present, verifyPresentation, disclosedClaims,
  signReport, verifyReport} from './index.js';

const subject = '["expert","v1"]';
const report = {
  disposition:'qualified', estimator:'cep-logistic/0.1.0',
  input_sha256:'private-input-digest', eligible:140, excluded:3,
  uncertainty_method:'conditional', limitations:['illustrative'],
  specification:{construct_ref:'case resolution', rubric:'r1', target_population:'claims',
    observed_population:'sample', assignment:'unknown', scale_id:'local', scale_revision:'1',
    window:'2026-Q3'},
  estimates:[{kind:'proficiency',identity:subject,value:1.8,interval_95:[1.4,2.2]}],
};
test('BBS selectively discloses signed claims, rejects altered claims and replay', async () => {
  const keys = await generateIssuerKey();
  const credential = await issue(report, {issuer:'issuer-a',subject,privateNote:'sensitive'}, keys);
  const challenge = {challenge:'verifier-nonce-1', audience:'verifier.example'};
  const presentation = await present(credential, keys.publicKey, challenge);
  const trust = {...challenge, publicKey:keys.publicKey, issuer:'issuer-a'};
  assert.equal(await verifyPresentation(presentation, trust), true);
  const claims = disclosedClaims(presentation);
  assert.equal(claims.proficiency, 1.8);
  assert.equal(claims.private_note, undefined);
  assert.equal(claims.input_commitment, undefined);
  assert.equal(JSON.stringify(presentation).includes('sensitive'), false);
  const modified = structuredClone(presentation);
  modified.disclosed.find(e => e[0] === 9)[1] = 99;
  assert.equal(await verifyPresentation(modified, trust), false);
  assert.equal(await verifyPresentation(presentation, {...trust, challenge:'replayed'}), false);
  assert.equal(await verifyPresentation(presentation, {...trust, audience:'other'}), false);
  assert.equal(await verifyPresentation(presentation, {...trust, issuer:'other'}), false);
  assert.equal(await verifyPresentation(presentation, {...trust,
    publicKey:(await generateIssuerKey()).publicKey}), false);
  const second = await present(credential, keys.publicKey, challenge);
  assert.notEqual(second.proof, presentation.proof);
  assert.equal(await verifyPresentation(second, trust), true);
});
test('ordinary signed report validates exact bytes, not a ZKP', () => {
  const {privateKey,publicKey} = generateKeyPairSync('ed25519');
  const bytes = Buffer.from(JSON.stringify(report));
  const signature = signReport(bytes, privateKey);
  assert.equal(verifyReport(bytes, signature, publicKey), true);
  assert.equal(verifyReport(Buffer.from('modified'), signature, publicKey), false);
});
