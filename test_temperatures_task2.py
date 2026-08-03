from calculator_agent import CalculatorAgent
import time

test_prompt = "What is 15 + 27?"
temperatures = [0.0, 0.3, 0.7, 1.0]

print()
print("Let me show you how Calculator Pirate responds at different temperatures...")
print()
time.sleep(1)

print(f"I'll ask: \"{test_prompt}\"")
print()
time.sleep(1)

for temp in temperatures:
    if temp == 0.0:
        print("At temperature 0.0 (very focused):")
    elif temp == 0.3:
        print("At temperature 0.3 (a little relaxed):")
    elif temp == 0.7:
        print("At temperature 0.7 (nice and balanced):")
    elif temp == 1.0:
        print("At temperature 1.0 (very creative):")
    
    agent = CalculatorAgent(
        model_name="llama3.2:3b",
        temperature=temp
    )
    
    response = agent.process_message(test_prompt)
    
    for char in response:
        print(char, end='', flush=True)
        time.sleep(0.02)
    print()
    print()
    time.sleep(1.5)

print("See how the personality changes but the math stays solid?")
print()
print("That's the magic of temperature in language models!")
print()
print("Want to try your own questions? Just run the main program.")
print()

input("Press Enter to exit...")