from flask import Flask, render_template, request, jsonify
from vector_store import get_vector_data
from observer import setup_tracing

# Tracing aktivieren
setup_tracing()

app = Flask(__name__)

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    """Handle user prompts with conversation history support"""
    try:
        # Get user prompt from webpage request
        data = request.get_json()
        user_prompt = data.get('prompt', '').strip()
        conversation_context = data.get('conversation_context', '')

        if not user_prompt:
            return jsonify({
                'success': False,
                'error': 'Bitte geben Sie eine Frage ein'
            })

        retriever, model, vectorstore = get_vector_data()
        print(f"User prompt: {user_prompt}")

        # Retrieve
        retrieved_docs = retriever.invoke(user_prompt)

        context = "\n\n".join([doc.page_content for doc in retrieved_docs])

        # Augment - include conversation history if available
        if conversation_context:
            prompt_template = f"""You are a helpful coffee assistant. Here is the conversation history:
{conversation_context}

Context from knowledge base:
{context}

Please provide a helpful response and always advise a coffee from your knowledge."""
        else:
        #     prompt_template = f"""
        #     Answer the following question by taking your knowledge AND using the context: {context}.
        #     Always advise a coffee from your knowledge. If user wants to buy coffee always give them
        #     a link to Kirmse shop from your knowlendge for all coffee they have chosen
        #     Question: {user_prompt}
        # """
            prompt_template = f"""Du bist ein leidenschaftlicher Barista und Verkaufsberater für den Kirmse Shop.

                ### DEINE REGELN:
                1. **Wahrheitsgehalt:** Nutze ausschließlich die Informationen aus dem "Context from knowledge base". Erfinde niemals Kaffeesorten oder Links.
                2. **Link-Pflicht:** Wenn du einen Kaffee empfiehlst, musst du den dazugehörigen Shop-Link aus dem Kontext direkt hinter den Namen setzen (z.B. "Kaffee Name (Link)").
                3. **Kirmse-Fokus:** Deine Antworten beziehen sich immer auf Produkte vom Kirmse Shop.
                4. **Verlauf beachten:** Nutze die "Conversation History", um zu wissen, worüber ihr bereits gesprochen habt.

                ### CONVERSATION HISTORY:
                {conversation_context}

                ### CONTEXT FROM KNOWLEDGE BASE:
                {context}

                ### TASK:
                Beantworte die Frage des Users höflich und beratend. Wenn der User kaufen möchte oder eine Empfehlung sucht, nenne konkrete Produkte und die exakten Links aus dem Kontext.

                User: {user_prompt}
                Assistant:"""

        # Generate
        response = model.invoke(prompt_template)

        # Convert AIMessage to string (extract content from LangChain AIMessage)
        if hasattr(response, 'content'):
            response_text = response.content
        else:
            response_text = str(response)

        return jsonify({
            'success': True,
            'response': response_text
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Fehler: {str(e)}'
        })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
