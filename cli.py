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
        entity = Domain(args.value)
    elif args.type.lower() == "email":
        entity = Email(args.value)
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
        target_entity = Domain(args.target)
    elif "email" in transform_name:
        target_entity = Email(args.target)
    else:
        target_entity = Domain(args.target)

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

def chat():
    # Interactive mock session for the OSINT agent
    print("Starting OSINTNeoAiCLI chat session...")
    print("Type 'exit' or 'quit' to end.")
    while True:
        try:
            user_input = input("OSINT> ")
            if user_input.lower() in ['exit', 'quit']:
                break
            print("OSINTNeoAi: Analyzing intelligence... (stub)")
        except KeyboardInterrupt:
            break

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
