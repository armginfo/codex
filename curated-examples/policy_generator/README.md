# Policy generator

A standalone adaptation of the [chapter 7 policy generator listing](../../examples/chapter-07/06-generate_policy_from_contract.py). This version reads a small JSON contract using the Python standard library. It is not a drop-in replacement for the printed YAML-based generator: the input schema, package, and predicate name differ.

## Run the Python tests

From the repository root, using Python 3.11:

```sh
python3 -B -m unittest discover -s curated-examples/policy_generator -p 'test_*.py' -v
```

The two tests check selected output text and reject an expression-injection tool name. They do not execute Rego.

## Input and output

[`agent_contract.json`](agent_contract.json) supplies three tools: `search_cases`, `get_case`, and `escalate_case`. The generator reads the `tools` list and each tool's `name` and `allowed_case_states`. It does not use the sample's `agent` or `version` fields.

[`generate_policy.py`](generate_policy.py) requires nonempty tool and state lists and rejects duplicate tool names. Tool names and states must match `[A-Za-z][A-Za-z0-9_-]{0,63}`. States are deduplicated and sorted; rules retain the input tool order. Values are serialized as JSON strings in the emitted Rego.

The CLI takes a JSON source path and an output path. It writes the destination, replacing an existing file, and prints that path. The destination's parent directory must already exist. Generate into a temporary directory rather than overwriting a printed listing:

```sh
policy_dir="$(mktemp -d)"
python3 curated-examples/policy_generator/generate_policy.py \
  curated-examples/policy_generator/agent_contract.json \
  "$policy_dir/generated_agent_policy.rego"
```

The generated package is `agent.policy`, with one `contract_allows` rule per tool. Each rule matches `input.tool` and membership of `input.case.state` in that tool's state set.

## Optional Rego validation

Install OPA 1.x separately and ensure `opa` is on your path. In the same shell, after generation above:

```sh
opa version
opa check "$policy_dir/generated_agent_policy.rego"
opa test "$policy_dir/generated_agent_policy.rego" \
  curated-examples/policy_generator/generated_policy_test.rego -v
opa eval --data "$policy_dir/generated_agent_policy.rego" \
  'data.agent.policy.contract_allows with input as {"tool": "search_cases", "case": {"state": "review"}}'
```

The generated rules use Rego v1 syntax, including `if` and `in`. These commands target OPA 1.x, not older OPA defaults. The three [Rego tests](generated_policy_test.rego) cover a known tool and state, an unknown tool, and an unknown state. They are not run by the repository validator or Python unittest suite.

## Authorization boundary

`contract_allows` is a predicate, not a complete authorization decision. No `allow` rule or default-false rule is generated. If no rule matches, the predicate is undefined, not an explicit `false`. A caller must treat anything other than an explicit permitted decision as denied.

The predicate checks only the supplied tool and case state. It does not authenticate a caller, verify the state against a trusted source, check tenant or resource entitlements, validate tool arguments, require approval, or enforce a tool call. Integrate those checks in a separately reviewed authorization and enforcement design. Passing text or Rego tests is not evidence of complete authorization.

See [validation limits](../../docs/validation.md) and [all curated examples](../README.md).
