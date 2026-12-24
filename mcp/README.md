# MCP server for the open road safety data

A small server that lets an assistant look up records of this dataset: bridges with their linked records, road works, crashes, traffic counts, signs, detours, pavement and modelled traffic. It follows the Model Context Protocol (standard input and output), runs on your own computer, only reads, and sends nothing to other hosts. Python 3.8 or later, standard library only. The assistant that you connect it to sees the answers.

## Make the data file

The server reads one SQLite file, about 2.7 GB. Make it once from the Parquet files, and again after a new version of the data. This step needs pyarrow and takes one to three minutes.

```
git clone https://github.com/sabaazdn73/open-road-safety-data-be-nl-de.git
cd open-road-safety-data-be-nl-de/mcp
pip install pyarrow
python3 build_db.py
```

## Connect it

Claude desktop app: open [open-road-safety-data.mcpb](open-road-safety-data.mcpb), install it, and choose the file road_data.sqlite that you made.

Claude Code, Codex (its settings are shared with the ChatGPT desktop app) and Gemini CLI, each with one command:

```
claude mcp add --scope user open-road-safety-data -- python3 /path/to/mcp/server.py
codex mcp add open-road-safety-data -- python3 /path/to/mcp/server.py
gemini mcp add --scope user open-road-safety-data python3 /path/to/mcp/server.py
```

Any other client that starts local servers (Cursor: `~/.cursor/mcp.json`; GitHub Copilot in VS Code: `.mcp.json` of the workspace or `~/.copilot/mcp-config.json`):

```json
{
  "mcpServers": {
    "open-road-safety-data": {
      "command": "python3",
      "args": ["/path/to/open-road-safety-data-be-nl-de/mcp/server.py"]
    }
  }
}
```

If the data file is in another place, add `"env": {"ROAD_DATA_DB": "/path/to/road_data.sqlite"}`.

## Tools

| Tool | Use |
|---|---|
| about | Version, tables with rows and countries, rules for use, how to cite |
| describe_table | Fields of a table with their meaning |
| find_bridges | Structures by region, municipality, name, road, owner, year, restriction or distance |
| get_bridge | One structure with every linked record |
| near | Everything around a point, per table |
| crash_counts | Number of crashes in a region or a circle, by up to three fields |
| find_works | Road works by place, road, kind, closure or date |
| traffic_counts | Counting places with their values per year |
| road_attributes | Speed limits, width, lanes, limits, transport networks, cycle paths, barriers, junctions and structures of a road, a region or a circle |
| region_profile | Totals of a region and of its regions of NUTS level 3 |
| sources | Holder, licence, period and address of each source |
| sql | One read-only SELECT for other questions; stops after 25 seconds |

One call from the command line:

```
python3 server.py --cli crash_counts '{"region": "BE22", "by": ["year", "severity"]}'
```

## Limits

- The answers hold what the files hold. Read Limits in the [README of the dataset](../README.md) first.
- A link between a crash and a bridge, a road or a work is a relation in space, not a cause.
- Outlines of works and detours (field wkt) are not in the SQLite file. They are in the Parquet files.
- A circle holds only records with coordinates: 11% of the Belgian crashes have none, and 18% of the Dutch crashes are placed only on a street or in a municipality.
- A name that fits several regions is refused with the list of codes. A municipality is not a region: use municipality in find_bridges, or near. Accents and capitals do not matter in find_bridges: Damwald finds Damwâld.
- The licences of the sources apply to the answers too. The answers name the holders of the sources behind the records that were found; for an answer of sql, look them up with the tool sources.

## Checks

`python3 test_server.py` starts the server, compares its answers with the Parquet files and tries wrong input (72 checks, needs pandas). `python3 pack.py` writes the bundle after a change of server.py or manifest.json.
