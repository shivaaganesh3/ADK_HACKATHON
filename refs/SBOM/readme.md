# SBOM Reference for CVE Auto-Analyzer

This folder contains canonical SBOM examples and tools the AI agents should use when implementing SBOM ingestion and normalization.

Preferred format: CycloneDX (JSON). Also supports SPDX and minimal JSON forms.

Files:
- cyclonedx_example.json     : CycloneDX 1.4 example (recommended)
- minimal_example.json       : Minimal components array (fast tests)
- spdx_example.json          : Minimal SPDX example
- parser_prompt.txt          : Prompt for AI agent to implement robust SBOM parser
- normalize.py               : Python script to normalize SBOMs to canonical list
- generate_commands.txt      : Commands to generate SBOMs using syft and call GitHub SBOM API
