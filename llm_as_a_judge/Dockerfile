FROM nvidia/cuda:12.4.0-runtime-ubuntu22.04

RUN apt-get update && \
    apt-get install -y python3.10 python3.10-venv python3-pip curl zstd && \
    rm -rf /var/lib/apt/lists/*

RUN ln -s /usr/bin/python3.10 /usr/local/bin/python && \
    ln -s /usr/bin/pip3 /usr/local/bin/pip

# Install Python requirements into the virtual environment
COPY requirements.txt /app/


# Install Ollama
RUN curl -fsSL https://ollama.com/install.sh | sh
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r /app/requirements.txt
RUN pip install scipy

# Set working directory and copy code
WORKDIR /app
COPY llm_as_a_judge_bilingual.py /app/
COPY ./data /app/data
COPY laaj.py /app/ 
COPY human_eval_25.json /app/
COPY human_eval_25_sr.json /app/
# Expose Ollama's default port
EXPOSE 11434

# Run the script
#CMD ollama serve & sleep 5 && ollama pull "llama3.1:8b-instruct-q8_0" && python -i llm_as_a_judge_bilingual.py "llama3.1:8b-instruct-q8_0" "sr"

CMD ollama serve & sleep 5 && ollama pull "llama3.1:8b-instruct-q8_0" && ollama pull "gemma3:12b-it-qat" && ollama pull "MichelRosselli/apertus:8b-instruct-2509-bf16" && ollama pull "gemma3:27b-it-qat" && ollama pull "mixtral:8x7b" && python -i laaj.py "sr" "llama3.1:8b-instruct-q8_0" "gemma3:27b-it-qat" "gemma3:12b-it-qat" "mixtral:8x7b" "MichelRosselli/apertus:8b-instruct-2509-bf16"
#"MichelRosselli/apertus:8b-instruct-2509-bf16" "gemma3:27b-it-qat" "mixtral:8x7b"
