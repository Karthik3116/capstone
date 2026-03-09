import google.generativeai as genai

genai.configure(api_key="AIzaSyB41jDHW_50zFSicoE9oK-K1gdGUsJrWSc")

prompt = "Say hello in one sentence."

print("\nTesting models:\n")

for model in genai.list_models():
    if "generateContent" in model.supported_generation_methods:
        try:
            m = genai.GenerativeModel(model.name)
            response = m.generate_content(prompt)

            print(f"✅ WORKING: {model.name}")
            print("Response:", response.text)
            print("-" * 40)

        except Exception as e:
            print(f"❌ FAILED: {model.name}")
            print("Error:", e)
            print("-" * 40)