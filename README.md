# Turbo Bengal

A custom MCP server for the SANS SIFT Workstation that reduces AI hallucinations in digital forensics and incident response (DFIR).

Built for the [FIND EVIL! Hackathon](https://findevil.devpost.com/) by SANS Institute.

## What This Is

A purpose-built Model Context Protocol (MCP) server that exposes SIFT Workstation forensic tools as typed, structured functions instead of generic shell commands. The agent physically cannot run destructive commands because the server does not expose them.

On top of the MCP server, a self-correction loop lets the agent evaluate its own findings, identify gaps, and re-run analysis with adjusted parameters. An accuracy benchmarking harness measures hallucination frequency and false positive rates against known-good case data.

## Architecture

- **Custom MCP Server**: typed Python functions wrapping SIFT tools (Volatility, Plaso, Sleuth Kit, RegRipper, AmCache). Input validation via schemas, structured JSON output instead of raw stdout.
- **Self-Correction Loop**: run, self-evaluate against verifiable criteria, log failure mode, adjust, retry. Hard iteration cap. Full traces preserved.
- **Benchmarking Harness**: runs baseline Protocol SIFT and our agent against identical case data, scores accuracy and hallucination rate.

## Project Structure

```
turbo-bengal/
├── src/
│   ├── server/          # MCP server implementation
│   ├── tools/           # Wrapped SIFT tool functions
│   ├── loop/            # Self-correction loop controller
│   └── bench/           # Benchmarking harness
├── tests/
├── case-data/           # Not committed, see .gitignore
├── docs/
└── requirements.txt
```

## Setup

Requires: SANS SIFT Workstation, Python 3.10+

```bash
git clone https://github.com/Asher94/turbo-bengal.git
cd turbo-bengal
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## License

Apache 2.0. See [LICENSE](LICENSE).
