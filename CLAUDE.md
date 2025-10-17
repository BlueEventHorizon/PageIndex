# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

PageIndex is a lightweight Markdown document processor that transforms long Markdown files into hierarchical tree structures optimized for LLM consumption. It uses document structure (header levels) and optional LLM reasoning for generating summaries and document descriptions.

Key features:
- Generates semantic tree structures from Markdown headers (`#`, `##`, `###`, etc.)
- Uses OpenAI API for intelligent summarization and document description
- Optional tree thinning to merge small sections
- Line number-based indexing for easy reference back to source

## Development Commands

### Environment Setup
```bash
# Install dependencies
pip3 install --upgrade -r requirements.txt

# Set up environment variables
# Create a .env file with: CHATGPT_API_KEY=your_openai_key_here
```

### Running PageIndex

#### Process a Markdown document
```bash
python3 run_pageindex.py --md_path /path/to/document.md
```

#### Common optional parameters
```bash
--model gpt-4o-2024-11-20          # OpenAI model to use
--if-add-node-id yes/no             # Add node IDs to structure (default: yes)
--if-add-node-summary yes/no        # Generate summaries for nodes (default: yes)
--if-add-doc-description yes/no     # Generate document description (default: no)
--if-add-node-text yes/no           # Include full text in nodes (default: no)
--if-thinning yes/no                # Apply tree thinning (default: no)
--thinning-threshold 5000           # Min tokens before merging nodes
--summary-token-threshold 200       # Token threshold for summaries
```

### Output
Generated tree structures are saved to `./results/{document_name}_structure.json`

## Code Architecture

### Core Processing Pipeline

The Markdown processing follows a streamlined pipeline:

1. **Markdown Parsing** (`page_index_md.py`: `extract_nodes_from_markdown()`)
   - Uses regex to extract headers while respecting code blocks
   - Extracts header level from number of `#` symbols
   - Returns list of nodes with titles, line numbers, and levels

2. **Text Content Extraction** (`extract_node_text_content()`)
   - Extracts text content for each section
   - Text spans from current header to next header (or end of document)

3. **Optional Tree Thinning** (`tree_thinning_for_index()`)
   - Calculates token counts for each node including all descendants
   - Merges small sections that fall below threshold into parent
   - Helps reduce structure size while maintaining content

4. **Tree Building** (`build_tree_from_nodes()`)
   - Constructs hierarchical tree based on header levels
   - Uses stack-based algorithm to track parent-child relationships
   - Level 1 (`#`) becomes root, level 2 (`##`) becomes child, etc.

5. **Enhancement** (optional)
   - Node ID assignment (`write_node_id()`)
   - Summary generation (`generate_summaries_for_structure_md()`)
   - Document description (`generate_doc_description()`)

### Key Modules

**`pageindex/page_index_md.py`** (Markdown processing)
- `md_to_tree()`: Entry point for Markdown processing
- `extract_nodes_from_markdown()`: Parses headers from Markdown (respects code blocks)
- `extract_node_text_content()`: Extracts text for each section
- `update_node_list_with_text_token_count()`: Calculates tokens for each node + descendants
- `tree_thinning_for_index()`: Merges small sections to meet token thresholds
- `build_tree_from_nodes()`: Constructs hierarchy based on header levels
- Uses line numbers for indexing instead of page numbers

**`pageindex/utils.py`** (Shared utilities)
- `ChatGPT_API()` / `ChatGPT_API_async()`: OpenAI API wrappers with retry logic
- `count_tokens()`: Token counting using tiktoken
- `ConfigLoader`: Loads config from config.yaml and merges with user options
- `JsonLogger`: Structured logging to JSON files
- Tree manipulation: `structure_to_list()`, `list_to_tree()`, `write_node_id()`
- Summary generation: `generate_node_summary()`, `generate_summaries_for_structure()`
- Document description: `generate_doc_description()`

**`run_pageindex.py`** (CLI entry point)
- Argument parsing for Markdown processing
- Calls `md_to_tree()` with appropriate parameters
- Saves output JSON structure to `./results/`

**`pageindex/config.yaml`** (Default configuration)
- Default model and feature flags
- Referenced by ConfigLoader for consistent defaults

### Important Implementation Details

**Header Level Detection**: The system uses regex pattern `^(#{1,6})\s+(.+)$` to detect headers:
- Respects code blocks (triple backticks) - headers inside code blocks are ignored
- Supports up to 6 levels of nesting (standard Markdown)
- Empty lines are skipped

**Tree Thinning Algorithm**:
- Processes nodes from bottom-up (children before parents)
- For each node, calculates total tokens including all descendants
- If below threshold, merges all children's text into parent node
- Helps create more manageable structures for LLM consumption

**Async Summary Generation**: Uses `asyncio.gather()` to generate summaries for all nodes in parallel, significantly reducing total processing time.

**Structure Format**: The output JSON has a recursive tree structure:
```json
{
  "title": "Section Title",
  "node_id": "0001",
  "line_num": 42,
  "summary": "Generated summary..." or "prefix_summary": "..." (for non-leaf nodes),
  "nodes": [/* child nodes */]
}
```

**Summary Types**:
- Leaf nodes (no children): Get `summary` field
- Parent nodes (with children): Get `prefix_summary` field for content before first child
- If section text is under token threshold, uses original text instead of generating summary

## Configuration

Default settings are in `pageindex/config.yaml`. The ConfigLoader merges these with runtime arguments. Key settings:
- `model`: OpenAI model (default: gpt-4o-2024-11-20)
- `if_add_node_id`: Add sequential IDs to nodes (default: yes)
- `if_add_node_summary`: Generate AI summaries (default: yes)
- `if_add_doc_description`: Generate overall document description (default: no)
- `if_add_node_text`: Include full text in output (default: no)

## API Key Setup

The system requires an OpenAI API key set via environment variable:
- Set `CHATGPT_API_KEY` in a `.env` file in the project root
- Uses `python-dotenv` to load the key automatically

## Performance Characteristics

This Markdown-only version is significantly lighter than PDF processing:
- **No OCR/PDF parsing overhead** - simple text file reading
- **No TOC detection phase** - structure is explicit in headers
- **No verification/fixing loops** - structure is deterministic
- **Minimal LLM calls** - only for optional summary/description generation
- **Fast processing** - typical markdown files process in seconds
