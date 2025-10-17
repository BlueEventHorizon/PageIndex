import argparse
import os
import json
import asyncio
from pageindex import md_to_tree
from pageindex.utils import ConfigLoader

if __name__ == "__main__":
    # Set up argument parser
    parser = argparse.ArgumentParser(description='Process Markdown document and generate tree structure')
    parser.add_argument('--md_path', type=str, required=True, help='Path to the Markdown file')

    parser.add_argument('--model', type=str, default='gpt-4o-2024-11-20', help='Model to use')

    parser.add_argument('--if-add-node-id', type=str, default='yes',
                      help='Whether to add node id to the node')
    parser.add_argument('--if-add-node-summary', type=str, default='yes',
                      help='Whether to add summary to the node')
    parser.add_argument('--if-add-doc-description', type=str, default='no',
                      help='Whether to add doc description to the doc')
    parser.add_argument('--if-add-node-text', type=str, default='no',
                      help='Whether to add text to the node')

    # Markdown specific arguments
    parser.add_argument('--if-thinning', type=str, default='no',
                      help='Whether to apply tree thinning')
    parser.add_argument('--thinning-threshold', type=int, default=5000,
                      help='Minimum token threshold for thinning')
    parser.add_argument('--summary-token-threshold', type=int, default=200,
                      help='Token threshold for generating summaries')
    args = parser.parse_args()

    # Validate Markdown file
    if not args.md_path.lower().endswith(('.md', '.markdown')):
        raise ValueError("Markdown file must have .md or .markdown extension")
    if not os.path.isfile(args.md_path):
        raise ValueError(f"Markdown file not found: {args.md_path}")

    # Process markdown file
    print('Processing markdown file...')

    # Use ConfigLoader to get consistent defaults
    config_loader = ConfigLoader()

    # Create options dict with user args
    user_opt = {
        'model': args.model,
        'if_add_node_summary': args.if_add_node_summary,
        'if_add_doc_description': args.if_add_doc_description,
        'if_add_node_text': args.if_add_node_text,
        'if_add_node_id': args.if_add_node_id
    }

    # Load config with defaults from config.yaml
    opt = config_loader.load(user_opt)

    toc_with_page_number = asyncio.run(md_to_tree(
        md_path=args.md_path,
        if_thinning=args.if_thinning.lower() == 'yes',
        min_token_threshold=args.thinning_threshold,
        if_add_node_summary=opt.if_add_node_summary,
        summary_token_threshold=args.summary_token_threshold,
        model=opt.model,
        if_add_doc_description=opt.if_add_doc_description,
        if_add_node_text=opt.if_add_node_text,
        if_add_node_id=opt.if_add_node_id
    ))

    print('Parsing done, saving to file...')

    # Save results
    md_name = os.path.splitext(os.path.basename(args.md_path))[0]
    output_dir = './results'
    output_file = f'{output_dir}/{md_name}_structure.json'
    os.makedirs(output_dir, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(toc_with_page_number, f, indent=2, ensure_ascii=False)

    print(f'Tree structure saved to: {output_file}')
