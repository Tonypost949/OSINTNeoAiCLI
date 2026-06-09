import os
import json
from google import genai
from google.genai import types

class OSINTAgent:
    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY")
        if self.api_key:
            self.client = genai.Client(api_key=self.api_key)
        else:
            self.client = None
        
        # Maintain conversation history
        self.history = []

    def is_configured(self):
        return self.client is not None

    def generate_response(self, user_input, graph_context, tools_file="data/tools.json"):
        if not self.is_configured():
            return (
                "Gemini API key is not configured.\n"
                "Please set the GEMINI_API_KEY environment variable to enable AI chat.\n"
                "You can get a free key from Google AI Studio."
            )

        tools_context = "No tools loaded."
        if os.path.exists(tools_file):
            try:
                with open(tools_file, "r", encoding="utf-8") as f:
                    tools_data = json.load(f)
                    tools_list = tools_data.get("tools", [])
                    tools_context = f"Available OSINT Tools: {len(tools_list)}\n"
                    # Include a sample of top 50 to avoid exceeding context too easily if there's thousands
                    for t in tools_list[:50]:
                        tools_context += f"- {t.get('name')} ({t.get('category')}): {t.get('description')}\n"
            except Exception as e:
                tools_context = f"Error loading tools: {e}"

        # Serialize graph context
        graph_str = "Empty"
        if graph_context:
            graph_str = "\n".join([f"- [{e.type}] {e.value}" for e in graph_context])

        system_instruction = f"""You are OSINTNeoAi, an advanced OSINT intelligence assistant.
Your goal is to help the user analyze their gathered intelligence and recommend tools.

Current Investigation Graph (Entities found):
{graph_str}

{tools_context}
"""
        
        try:
            # We don't use multi-turn chat object here directly to keep it simple, 
            # we just pass history manually.
            contents = self.history.copy()
            contents.append(
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=user_input)]
                )
            )
            
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.3
                )
            )
            
            # Save to history
            self.history.append(
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=user_input)]
                )
            )
            self.history.append(
                types.Content(
                    role="model",
                    parts=[types.Part.from_text(text=response.text)]
                )
            )
            
            return response.text
        except Exception as e:
            return f"AI Error: {e}"

# Usage