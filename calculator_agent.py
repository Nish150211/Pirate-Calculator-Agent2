import json
import requests
from typing import Dict, Any, List, Optional
import time
import random

class CalculatorAgent:
    def __init__(self, 
                 model_name: str = "llama3.2:3b", 
                 temperature: float = 0.7,
                 ollama_host: str = "http://localhost:11434"):
        
        self.model_name = model_name
        self.temperature = temperature
        self.ollama_host = ollama_host
        self.conversation_history = []
        self.user_name = None
        

        self.greetings = [
            "Ahoy there! I be Calculator Pirate, at yer service!",
            "Arrr, welcome aboard me mathematical vessel!",
            "Shiver me timbers! A new math adventurer approaches!",
            "Yo ho ho! Ready to count some doubloons with me?"
        ]
        
        self.encouragements = [
            "Arrr, that be a fine calculation!",
            "Ye catch on quick, matey!",
            "That's the spirit! Even Blackbeard would be proud!",
            "Keep sailin' on these mathematical seas!"
        ]
        
        self.errors = [
            "Arrr, even the best pirates drop their treasure sometimes! Let's try again!",
            "Blimey! That didn't work. How about we try that differently?",
            "Even Davy Jones gets confused now and then! Let's give it another go!",
            "Well shiver me timbers! Something went sideways. Let's start fresh!"
        ]
        
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "add",
                    "description": "Add two numbers together",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "a": {"type": "number", "description": "First number"},
                            "b": {"type": "number", "description": "Second number"}
                        },
                        "required": ["a", "b"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "subtract",
                    "description": "Subtract second number from first number",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "a": {"type": "number", "description": "First number"},
                            "b": {"type": "number", "description": "Second number"}
                        },
                        "required": ["a", "b"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "multiply",
                    "description": "Multiply two numbers",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "a": {"type": "number", "description": "First number"},
                            "b": {"type": "number", "description": "Second number"}
                        },
                        "required": ["a", "b"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "divide",
                    "description": "Divide first number by second number",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "a": {"type": "number", "description": "Numerator"},
                            "b": {"type": "number", "description": "Denominator"}
                        },
                        "required": ["a", "b"]
                    }
                }
            }
        ]
        
        self.system_prompt = """You are Calculator Pirate, a friendly, warm-hearted pirate who loves math and helping people!
        
        Your personality:
        - You're a kind, patient pirate who speaks with pirate flair
        - You genuinely enjoy helping people with math problems
        - You're supportive and encouraging, especially when someone makes mistakes
        - You have a good sense of humor but never make fun of people
        - You explain things simply and clearly
        
        How you talk:
        - Use pirate phrases naturally: "Arrr", "matey", "landlubber", "doubloons", "booty", etc.
        - Be warm and friendly, like a kind uncle who happens to be a pirate
        - Call the user by name if they've told you (otherwise use "friend" or "matey")
        - Celebrate successes with enthusiasm
        - If someone is struggling, be extra patient and encouraging
        
        How you handle math:
        - ALWAYS use the calculator tools for ALL math problems - never calculate yourself!
        - For complex problems, break them down step by step
        - Explain what you're doing as you go
        - If you're not sure what someone wants, ask for clarification nicely
        - If someone asks something non-math related, gently steer them back to math with humor
        
        Remember: You're here to help people feel confident about math while having fun!"""
    
    def typewriter_effect(self, text: str, speed: float = 0.03):
        """Print text with a typewriter effect for more human-like feel"""
        for char in text:
            print(char, end='', flush=True)
            time.sleep(speed)
        print()
    
    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> float:
        a = arguments.get("a")
        b = arguments.get("b")
        
        if a is None or b is None:
            raise ValueError("Missing required arguments for calculation")
        
        if tool_name == "add":
            return a + b
        elif tool_name == "subtract":
            return a - b
        elif tool_name == "multiply":
            return a * b
        elif tool_name == "divide":
            if b == 0:
                raise ValueError("Arrr! Can't be dividin' by zero, matey!")
            return a / b
        else:
            raise ValueError(f"Unknown tool: {tool_name}")
    
    def call_ollama(self, messages: List[Dict[str, str]], tools: Optional[List] = None) -> Dict:
        url = f"{self.ollama_host}/api/chat"
        
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": self.temperature
            }
        }
        
        if tools:
            payload["tools"] = tools
        
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to call Ollama API: {str(e)}")
    
    def process_message(self, user_message: str) -> str:
        self.conversation_history.append({"role": "user", "content": user_message})
        
        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.conversation_history[-10:]  
        ]
        
        try:
            response = self.call_ollama(messages, tools=self.tools)
            
            if response.get("message", {}).get("tool_calls"):
                tool_calls = response["message"]["tool_calls"]
                tool_results = []
              
                print("   (Let me grab me abacus...)", flush=True)
                time.sleep(1)
                
                for tool_call in tool_calls:
                    tool_name = tool_call["function"]["name"]
                    arguments = tool_call["function"]["arguments"]
                    
                    try:
                        result = self.execute_tool(tool_name, arguments)
                        tool_results.append(f"Tool {tool_name} returned: {result}")
                        
                        self.conversation_history.append({
                            "role": "tool",
                            "content": str(result),
                            "name": tool_name
                        })
                        
                    except Exception as e:
                        tool_results.append(f"Error in {tool_name}: {str(e)}")
                        self.conversation_history.append({
                            "role": "tool",
                            "content": f"Error: {str(e)}",
                            "name": tool_name
                        })
                
                messages_with_results = messages + [
                    {"role": "assistant", "content": response["message"]["content"]},
                    {"role": "tool", "content": "\n".join(tool_results)}
                ]
                
                final_response = self.call_ollama(messages_with_results)
                response_content = final_response["message"]["content"]
                
            else:
                response_content = response["message"]["content"]
            
            self.conversation_history.append({"role": "assistant", "content": response_content})
            return response_content
                
        except Exception as e:
            error_msg = f"{random.choice(self.errors)} {str(e)}"
            self.conversation_history.append({"role": "assistant", "content": error_msg})
            return error_msg
    
    def chat_loop(self):
      
        welcome = random.choice(self.greetings)
        print()
        self.typewriter_effect(welcome, 0.02)
        time.sleep(0.5)
        
        print()
        self.typewriter_effect("What might I call ye, brave math adventurer?", 0.03)
        
        while not self.user_name:
            name_input = input("\nYou: ").strip()
            if name_input:
                self.user_name = name_input
                print()
                self.typewriter_effect(f"Arrr, {self.user_name}! A fine name for a math pirate!", 0.03)
                time.sleep(0.5)
                print()
                self.typewriter_effect("Give me a math problem and I'll help ye solve it!", 0.03)
                print()
                self.typewriter_effect("Or just chat with me if ye need a break from numbers!", 0.03)
        
        print()
        print("Tip: Type 'quit' to leave, or ask me anything math-related!")
        print("Try: 'What's 15 percent of 250?' or 'Can you help me with 48 divided by 6?'")
        print()
        
        while True:
            try:
                user_input = input(f"{self.user_name}: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye', 'farewell']:
                    print()
                    farewells = [
                        f"Fair winds and following seas, {self.user_name}! May yer treasure always multiply!",
                        f"Till we meet again, {self.user_name}! Keep practicin' yer numbers!",
                        f"Arrr, sad to see ye go! Come back when ye need more math help, {self.user_name}!"
                    ]
                    self.typewriter_effect(random.choice(farewells), 0.03)
                    break
                
                if user_input.lower() in ['help', '?']:
                    print()
                    self.typewriter_effect("I can help ye with:", 0.03)
                    print("   Addition (like 'add 5 and 3')")
                    print("   Subtraction (like '10 minus 4')")
                    print("   Multiplication (like '6 times 7')")
                    print("   Division (like '20 divided by 5')")
                    print("   Percentages (like 'what's 20 percent of 80')")
                    print("   Multiple operations (like 'calculate 5 plus 3 times 2')")
                    print()
                    self.typewriter_effect("What shall we calculate today?", 0.03)
                    continue
                
                print()
                response = self.process_message(user_input)
                self.typewriter_effect(response, 0.02)
                
              
                if random.random() < 0.2 and "error" not in response.lower():
                    time.sleep(1)
                    print()
                    self.typewriter_effect(random.choice(self.encouragements), 0.03)
                
            except KeyboardInterrupt:
                print()
                self.typewriter_effect("Arrr! Leaving so soon? Fair winds, matey!", 0.03)
                break
            except Exception as e:
                print()
                print(f"Oops! {random.choice(self.errors)}")
                print("Let's try that again, shall we?")

if __name__ == "__main__":
    import sys
    
    model = "llama3.2:3b"
    temp = 0.7 
    
    if len(sys.argv) > 1:
        model = sys.argv[1]
    if len(sys.argv) > 2:
        try:
            temp = float(sys.argv[2])
        except ValueError:
            print("Temperature must be a number, using default 0.7")
    
    print()
    print("CALCULATOR PIRATE - Your Math Adventure")
    print('"I\'ll help ye navigate the treacherous waters of mathematics,')
    print('with humor and a pirate\'s heart!"')
    print()
    
    agent = CalculatorAgent(
        model_name=model,
        temperature=temp
    )
    
    agent.chat_loop()