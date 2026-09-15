# Reader materials manifest

## Printed illustrative listings

`examples/` contains all 53 code and configuration listings extracted directly from the ordered manuscript. `source-map.json` records each listing's chapter, source line, language, and SHA-256 digest. These listings illustrate patterns and may depend on services or context described in the book. They are not represented as one deployable application.

## Runnable curated examples

`curated-examples/policy_generator/` demonstrates contract-to-policy generation and includes unit tests.

`curated-examples/rag_diversity/` demonstrates document-diversity selection and includes unit tests.

Run all reader-material validation with:

```bash
python3 scripts/validate.py
```

Every example requires organisation-specific security review before production use.
