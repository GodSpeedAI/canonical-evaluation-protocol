//! The five-stage work chain carried by a `semantic_trace` envelope.
//!
//! The checks mirror `src/cep/godspeed.py`; the shared corpus holds both to the
//! same verdicts.

use crate::identity_digest;
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};

const POINTER: &str = "/extensions/godspeed.work_chain";

/// The order of the stages, and whose definitions each one is read by.
pub const STAGES: [(&str, &str); 5] = [
    ("goal", "domainforge"),
    ("rules", "sea-forge"),
    ("work", "realitytrace"),
    ("evidence", "cep"),
    ("kept", "cognate"),
];

/// Covers a stage and, through `previous`, every stage before it.
pub fn stage_digest(previous: &str, stage: &Value) -> String {
    let mut body = stage.clone();
    if let Some(map) = body.as_object_mut() {
        map.remove("digest");
    }
    identity_digest(&json!({ "previous": previous, "stage": body }))
}

/// What the first stage is chained to.
pub fn work_digest(work_ref: &str) -> String {
    identity_digest(&json!({ "work_ref": work_ref }))
}

fn text<'a>(value: &'a Value, key: &str) -> Option<&'a str> {
    value.get(key).and_then(Value::as_str)
}

fn list<'a>(value: &'a Value, key: &str) -> &'a [Value] {
    value
        .get(key)
        .and_then(Value::as_array)
        .map_or(&[], Vec::as_slice)
}

fn name<'a>(value: &'a Value, key: &str) -> &'a str {
    text(value, key).unwrap_or("<unnamed>")
}

pub(crate) fn verify(envelope: &Value) -> Vec<String> {
    let Some(chain) = envelope.pointer(POINTER) else {
        return vec!["missing extensions[\"godspeed.work_chain\"]".to_string()];
    };
    let stages = list(chain, "stages");
    let in_order = stages.len() == STAGES.len()
        && stages.iter().zip(STAGES).all(|(s, (stage, owner))| {
            text(s, "stage") == Some(stage) && text(s, "meaning_owner") == Some(owner)
        });
    if !in_order {
        return vec![
            "the stages must be goal, rules, work, evidence, kept, each with its owner".to_string(),
        ];
    }
    let mut problems = digests(chain, stages);
    problems.extend(states(chain, stages));
    problems.extend(authority(chain, stages));
    problems.extend(kept(stages));
    problems
}

fn digests(chain: &Value, stages: &[Value]) -> Vec<String> {
    let mut problems = Vec::new();
    let mut above = work_digest(text(chain, "work_ref").unwrap_or_default());
    for stage in stages {
        let says = text(stage, "digest").unwrap_or_default();
        if says != stage_digest(&above, stage) {
            problems.push(format!(
                "stage {}: digest does not cover what it says",
                name(stage, "stage")
            ));
        }
        above = says.to_string();
    }
    problems
}

fn states(chain: &Value, stages: &[Value]) -> Vec<String> {
    let mut problems = Vec::new();
    for stage in stages.iter().filter(|s| text(s, "state") == Some("holds")) {
        let which = name(stage, "stage");
        if !list(stage, "missing").is_empty() {
            problems.push(format!("stage {which}: holds while something is missing"));
        }
        if which != "kept" && list(stage, "refs").is_empty() {
            problems.push(format!("stage {which}: holds without naming a record"));
        }
        if list(stage, "refs")
            .iter()
            .any(|r| r.get("withheld").is_some())
        {
            problems.push(format!("stage {which}: holds on a withheld record"));
        }
    }
    let find = |state| stages.iter().find(|s| text(s, "state") == Some(state));
    let first = find("broken").or_else(|| find("open"));
    if text(chain, "state") != Some(first.and_then(|s| text(s, "state")).unwrap_or("holds")) {
        problems.push("the overall state is not that of the stages".to_string());
    }
    if text(chain, "stops_at") != first.and_then(|s| text(s, "stage")) {
        problems.push("stops_at is not the first stage that does not hold".to_string());
    }
    problems
}

fn authority(chain: &Value, stages: &[Value]) -> Vec<String> {
    let mut problems = Vec::new();
    let known: BTreeMap<&str, &Value> = list(chain, "authorities")
        .iter()
        .filter_map(|a| Some((text(a, "authority_ref")?, a)))
        .collect();
    let over = |a: &Value| matches!(text(a, "state"), Some("revoked" | "expired"));
    for (which, a) in &known {
        if over(a) && a.get("ended_at").is_none() {
            problems.push(format!("authority {which}: ended without saying when"));
        }
    }
    for (listed, key) in [("authorities", "authority_ref"), ("effects", "effect_ref")] {
        let mut seen = BTreeSet::new();
        for which in list(chain, listed).iter().map(|o| name(o, key)) {
            if !seen.insert(which) {
                problems.push(format!("{listed}: {which} is listed twice"));
            }
        }
    }
    for record in stages.iter().flat_map(|s| list(s, "refs")) {
        let Some(under) = text(record, "authority_ref") else {
            continue;
        };
        let which = name(record, "ref");
        match known.get(under) {
            None => problems.push(format!("record {which}: unknown authority")),
            Some(a) if over(a) && record.get("withheld").is_none() => problems.push(format!(
                "record {which}: still visible under ended authority"
            )),
            Some(_) => {}
        }
    }
    let mut unsettled = false;
    for effect in list(chain, "effects") {
        let which = name(effect, "effect_ref");
        let state = text(effect, "state");
        unsettled |= matches!(state, Some("pending" | "unknown"));
        let Some(under) = known.get(name(effect, "authority_ref")) else {
            problems.push(format!("effect {which}: unknown authority"));
            continue;
        };
        let at = text(effect, "committed_at");
        if state == Some("committed") && at.is_none() {
            problems.push(format!("effect {which}: committed without saying when"));
        }
        if !over(under) {
            continue;
        }
        if state == Some("pending") {
            problems.push(format!(
                "effect {which}: still pending under ended authority"
            ));
        }
        if let (Some("committed"), Some(at), Some(end)) = (state, at, text(under, "ended_at")) {
            if at >= end {
                problems.push(format!(
                    "effect {which}: committed after its authority ended"
                ));
            }
        }
    }
    if unsettled && text(&stages[2], "state") == Some("holds") {
        problems.push("stage work: holds while an effect is not settled".to_string());
    }
    problems
}

fn kept(stages: &[Value]) -> Vec<String> {
    let (evidence, kept) = (&stages[3], &stages[4]);
    if text(kept, "state") != Some("holds") {
        return Vec::new();
    }
    let refs = list(kept, "refs");
    if refs.is_empty() {
        return vec!["stage kept: holds with nothing kept".to_string()];
    }
    let mut problems = Vec::new();
    if refs
        .iter()
        .any(|r| text(r, "rests_on") != text(evidence, "digest"))
    {
        problems.push("stage kept: rests on other evidence".to_string());
    }
    if stages[..4]
        .iter()
        .any(|s| text(s, "state") != Some("holds"))
    {
        problems.push("stage kept: holds on a chain that does not".to_string());
    }
    problems
}
