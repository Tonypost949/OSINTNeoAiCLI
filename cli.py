import argparse
import sys
from core.entities import Domain, Email, Person, IPAddress, SocialProfile
from core.transforms import AVAILABLE_TRANSFORMS

# Simulated in-memory database of found entities
investigation_graph = []

def investigate(args):
    print(f"[*] Starting investigation on {args.type}: {args.value}")
    entity = None
    if args.type.lower() == "domain":
        entity = Domain(value=args.value)
    elif args.type.lower() == "email":
        entity = Email(value=args.value)
    else:
        print(f"[-] Unsupported entity type: {args.type}")
        return

    investigation_graph.append(entity)
    print(f"[+] Added to graph: {entity}")

def run_transform(args):
    transform_name = args.transform.lower()
    if transform_name not in AVAILABLE_TRANSFORMS:
        print(f"[-] Unknown transform: {args.transform}")
        return

    transform = AVAILABLE_TRANSFORMS[transform_name]
    
    # For demo, we just create a dummy entity to feed it based on the target value.
    # Ideally we would look up an existing entity by ID.
    # Let's infer type from transform name roughly.
    if "domain" in transform_name:
        target_entity = Domain(value=args.target)
    elif "email" in transform_name:
        target_entity = Email(value=args.target)
    else:
        target_entity = Domain(value=args.target)

    print(f"[*] Running {transform.name} on {target_entity}")
    results = transform.run(target_entity)
    
    if results:
        for r in results:
            investigation_graph.append(r)
            print(f"[+] Found new entity: {r}")
    else:
        print("[-] No results found.")

def report(args):
    print("\n--- Investigation Report ---")
    if not investigation_graph:
        print("No entities found. The graph is empty.")
    else:
        print(f"Total entities: {len(investigation_graph)}")
        for e in investigation_graph:
            print(f"  - {e}")
    print("----------------------------\n")

def learn(args):
    import os
    import requests
    import hashlib

    source = args.source
    content = ""
    
    if source.startswith("http://") or source.startswith("https://"):
        print(f"[*] Fetching material from {source}...")
        try:
            response = requests.get(source)
            response.raise_for_status()
            content = response.text
            
            # Special handling for Claude artifacts
            if "claude.ai/public/artifacts/" in source:
                import re
                import json
                print("[*] Detecting Claude artifact. Attempting to extract OSINT tools...")
                pattern = re.compile(r"\{cat:'(.*?)',name:'(.*?)',desc:'(.*?)',url:'(.*?)',tags:\[(.*?)\](?:.*?)\}")
                matches = pattern.findall(content)
                if matches:
                    print(f"[*] Extracted {len(matches)} tools from the artifact.")
                    tools_file = "data/tools.json"
                    existing_tools = {"tools": []}
                    if os.path.exists(tools_file):
                        try:
                            with open(tools_file, "r", encoding="utf-8") as f:
                                existing_tools = json.load(f)
                        except Exception:
                            pass
                    
                    # Prevent duplicates by name
                    existing_names = {t.get("name", "").lower() for t in existing_tools.get("tools", [])}
                    
                    added = 0
                    for m in matches:
                        name = m[1]
                        if name.lower() not in existing_names:
                            existing_tools["tools"].append({
                                "name": name,
                                "category": m[0],
                                "description": m[2].replace("\\'", "'"),
                                "url": m[3]
                            })
                            existing_names.add(name.lower())
                            added += 1
                    
                    if added > 0:
                        with open(tools_file, "w", encoding="utf-8") as f:
                            json.dump(existing_tools, f, indent=2)
                        print(f"[+] Added {added} new tools to data/tools.json")
                    else:
                        print("[*] No new tools found to add.")
                    
                    # Also save the raw text to knowledge base
                    content = f"Imported {len(matches)} OSINT tools from Claude Artifact: {source}"
            elif "text/html" in response.headers.get("Content-Type", ""):
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(content, 'html.parser')
                content = soup.get_text(separator='\n', strip=True)
        except Exception as e:
            print(f"[-] Failed to fetch from URL: {e}")
            return
    else:
        if os.path.exists(source):
            print(f"[*] Reading material from file: {source}")
            try:
                with open(source, "r", encoding="utf-8") as f:
                    content = f.read()
            except Exception as e:
                print(f"[-] Failed to read file: {e}")
                return
        else:
            print(f"[-] Source is not a valid URL or file path: {source}")
            return
            
    # Save to a knowledge base
    knowledge_dir = "data/knowledge"
    os.makedirs(knowledge_dir, exist_ok=True)
    
    # Generate a simple hash for the filename to avoid duplicates
    source_hash = hashlib.md5(source.encode('utf-8')).hexdigest()[:8]
    filename = f"learned_{source_hash}.txt"
    filepath = os.path.join(knowledge_dir, filename)
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"Source: {source}\n")
        f.write("-" * 40 + "\n")
        f.write(content)
        
    print(f"[+] Successfully ingested knowledge from {source}")
    print(f"[+] Saved to {filepath}")

def chat(args=None):
    # Interactive session for the OSINT agent
    import shlex
    from core.ai_agent import OSINTAgent
    
    agent = OSINTAgent()
    print("Starting OSINTNeoAiCLI chat session...")
    if not agent.is_configured():
        print("[!] GEMINI_API_KEY is not set. AI chat will be unavailable.")
        
    print("Type 'exit' or 'quit' to end. You can use commands like 'learn <url>'.")
    while True:
        try:
            user_input = input("OSINT> ").strip()
            if not user_input:
                continue
                
            if user_input.lower() in ['exit', 'quit']:
                break
                
            parts = shlex.split(user_input)
            cmd = parts[0].lower()
            
            if cmd == "learn" and len(parts) > 1:
                class DummyArgs:
                    source = parts[1]
                learn(DummyArgs())
            elif cmd == "investigate" and len(parts) > 2:
                class DummyArgs:
                    type = parts[1]
                    value = parts[2]
                investigate(DummyArgs())
            elif cmd == "transform" and len(parts) > 2:
                class DummyArgs:
                    transform = parts[1]
                    target = parts[2]
                run_transform(DummyArgs())
            elif cmd == "report":
                report(None)
            else:
                # Pass plain queries to AI
                print("OSINTNeoAi: Thinking...")
                response = agent.generate_response(user_input, investigation_graph)
                print(f"\n{response}\n")
        except (KeyboardInterrupt, EOFError):
            break
        except Exception as e:
            print(f"[-] Error: {e}")

def main():
    parser = argparse.ArgumentParser(description="OSINTNeoAi CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # investigate command
    parser_inv = subparsers.add_parser("investigate", help="Start an investigation on a target")
    parser_inv.add_argument("type", help="Type of target (e.g., domain, email)")
    parser_inv.add_argument("value", help="The target value")
    parser_inv.set_defaults(func=investigate)

    # transform command
    parser_trans = subparsers.add_parser("transform", help="Run a transform on a target")
    parser_trans.add_argument("transform", help="Name of the transform (e.g., DomainToIP)")
    parser_trans.add_argument("target", help="The target value to run the transform against")
    parser_trans.set_defaults(func=run_transform)

    # report command
    parser_rep = subparsers.add_parser("report", help="Generate an intelligence report")
    parser_rep.set_defaults(func=report)

    # learn command
    parser_learn = subparsers.add_parser("learn", help="Learn from a file or hyperlink")
    parser_learn.add_argument("source", help="URL or path to the file to learn from")
    parser_learn.set_defaults(func=learn)

    # chat command
    parser_chat = subparsers.add_parser("chat", help="Start an interactive AI chat")
    parser_chat.set_defaults(func=chat)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    args.func(args)

if __name__ == "__main__":
    main()
