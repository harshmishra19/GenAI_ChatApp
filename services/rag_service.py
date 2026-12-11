
from services.knowledge_base_service import semantic_search
from services.openai_service import client


def ask_knowledge_base(collection_name, question):
    results = semantic_search(
        collection_name,
        question,
        top_k=5
    )

    if not results:
        yield (
            "I couldn't find sufficient information "
            "in the selected knowledge base."
        )
        return

    
    context = ""

    for index, item in enumerate(results, start=1):

        context += f"""
        Source {index}
        Document: {item['source']}
        Page: {item['page']}
        Content: {item['text']}

        """

    
    prompt = f"""
    You are a knowledge base assistant.

    Answer the user's question ONLY using the
    information provided in the context below.

    Rules:
    1. Do not use your general knowledge.
    2. Do not invent or assume information.
    3. If the answer is not available in the context,
       say that the information was not found
       in the uploaded knowledge base.
    4. Provide document names and page numbers
       when supporting your answer.
    5. Be clear and concise.

    DOCUMENT CONTEXT:

    {context}

    USER QUESTION:

    {question}
    """


    response = client.models.generate_content_stream(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    for chunk in response:

        if chunk.text:
            yield chunk.text
