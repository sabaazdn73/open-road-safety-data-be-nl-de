# Use with an assistant or agent

Three ways, from the least to the most set-up. None needs an account or a key for the data.

| Way | Use it when | Needs |
|---|---|---|
| 1. By address | you want an answer now | an agent that can open web addresses and run Python or SQL |
| 2. As a skill | you ask such questions often | an agent that loads skills (a folder with a SKILL.md) and can run Python |
| 3. As a server | you want fast answers, also without internet | an assistant that connects to servers of the Model Context Protocol (MCP), Python 3.8, 4 GB of disk |

## 1. By address, for any agent

Give the agent this text and add your question:

```
Read https://raw.githubusercontent.com/sabaazdn73/open-road-safety-data-be-nl-de/main/AGENTS.md first.
Take the file addresses from files.json and the meaning of the fields from datapackage.json in the same repository.
How many injury crashes per year were there in the province of Limburg in Belgium, and which sources do the numbers come from?
```

A chat that cannot open web addresses can read a file that you attach: take the table from [files.json](files.json), or the data of a place from the [map](https://sabaazdn73.github.io/open-road-safety-data-be-nl-de/) (CSV files in one ZIP file).

## 2. As a skill

The branch [claude-plugin](https://github.com/sabaazdn73/open-road-safety-data-be-nl-de/tree/claude-plugin) holds the skill in 0.5 MB: instructions and 24 tables, an extract of version 2.0.2, with the fields and the sources. It is text only, uses no network and works with any agent that follows the open format of skills. The same branch is the plugin that is listed in the plugin directory of Claude since 24 December 2026:

<img src="docs/claude-directory.png" alt="Page of the plugin Open Road Safety Data: BE, NL, DE in the directory of Claude: published, listed in Claude Code, Cowork and the Claude apps" width="700">

| Agent | What to do |
|---|---|
| Claude apps, Cowork, Claude Code | open the plugin directory, search for Open Road Safety Data and install the plugin |
| Claude Code, from this repository | `/plugin marketplace add sabaazdn73/open-road-safety-data-be-nl-de@claude-plugin`, then `/plugin install open-road-safety-data-be-nl-de@open-road-safety-data` |
| Codex, Gemini CLI | the three lines below: both read the folder `~/.agents/skills` |
| GitHub Copilot in VS Code | the same lines with `~/.copilot/skills` |
| Cursor | the same lines with `.cursor/skills` in the folder of your project |
| Other agents | copy the folder `skills/open-road-safety-data` of the branch into the skills folder of the agent |

```
git clone --depth 1 --branch claude-plugin https://github.com/sabaazdn73/open-road-safety-data-be-nl-de road-skill
mkdir -p ~/.agents/skills
cp -r road-skill/skills/open-road-safety-data ~/.agents/skills/
```

The folder [skill/open-road-safety-data](skill/open-road-safety-data) of the branch main has another form of the skill, which reads the files of the dataset with a command-line script.

## 3. As an MCP server

The server in [mcp/](mcp/README.md) runs on your computer, only reads, and has 12 tools. Make its data file once, and again after a new version:

```
git clone --depth 1 https://github.com/sabaazdn73/open-road-safety-data-be-nl-de
cd open-road-safety-data-be-nl-de/mcp
pip install pyarrow
python3 build_db.py
```

Then connect it. Replace `/path/to` by the folder of the clone.

| Assistant | What to do |
|---|---|
| Claude, desktop app | open [open-road-safety-data.mcpb](mcp/open-road-safety-data.mcpb), install it and choose the file road_data.sqlite |
| Claude Code | `claude mcp add --scope user open-road-safety-data -- python3 /path/to/mcp/server.py` |
| Codex and the ChatGPT desktop app | `codex mcp add open-road-safety-data -- python3 /path/to/mcp/server.py` |
| Gemini CLI | `gemini mcp add --scope user open-road-safety-data python3 /path/to/mcp/server.py` |
| Cursor | the block below in `~/.cursor/mcp.json`, or in `.cursor/mcp.json` of a project |
| GitHub Copilot in VS Code | the block below in `.mcp.json` of the workspace, or in `~/.copilot/mcp-config.json` |
| Other assistants | the block below in their file for MCP servers |

```json
{
  "mcpServers": {
    "open-road-safety-data": {
      "command": "python3",
      "args": ["/path/to/mcp/server.py"]
    }
  }
}
```

On Windows the command is `python`.

## In your own code

Clone the repository, or fetch single tables with `python code/download.py`. The field source_id tells the source of a record, so your results can name it. For crashes and links the source is the same for a whole country and stands in [CATALOGUE.csv](CATALOGUE.csv).
