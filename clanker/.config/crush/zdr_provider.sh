# Contains providers which have ZDR.
provider add ollama \
    --name "Ollama Cloud" \
    --type ollama \
    --base-url "https://ollama.com/v1" \
    --discover-models true \
    --api-key "$OLLAMA_API_KEY"

model large ollama/glm-5.3-flash
model small ollama/gpt-oss:20b
