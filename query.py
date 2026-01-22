import asyncio
from sqlalchemy import text

from database import session_factory, async_session_factory
from vector_store import create_vector_data, get_vector_data

async def setup_vector_table():
    async with async_session_factory() as session:
        # Enable the pgvector extension
        await session.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))

        # Add the vector column to existing items table
        await session.execute(text("ALTER TABLE items ADD COLUMN IF NOT EXISTS embedding vector(3);"))

        await session.commit()
        print("Extension enabled and embedding column added!")

async def seed_data():
    async with async_session_factory() as session:
        user_prompt = text("""
            INSERT INTO items (name)
            VALUES (:name)
        """)

        data_to_insert = [
            {"name": "Milk"},
            {"name": "Bread"},
            {"name": "Apples"},
            {"name": "Coffee"}
        ]

        try:
            await session.execute(user_prompt, data_to_insert)

            await session.commit()
            print(f"Successfully inserted {len(data_to_insert)} items!")

        except Exception as e:
            await session.rollback()
            print(f"Error during insert: {e}")

async def get_all_items():
    async with async_session_factory() as session:
        user_prompt = text("SELECT * FROM items")
        result = await session.execute(user_prompt)

        items = result.mappings().all()
        for item in items:
            print(f"Item ID: {item['id']} - Name: {item['name']}")

        return items

async def clean_table():
    async with async_session_factory() as session:
        try:
            user_prompt = text("TRUNCATE TABLE langchain_pg_embedding RESTART IDENTITY;")

            print("Cleaning the 'items' table...")
            await session.execute(user_prompt)
            await session.commit()
            print("Table is now empty and IDs are reset!")

        except Exception as e:
            await session.rollback()
            print(f"Failed to clean table: {e}")


def user_query():
    retriever, model, vectorstore = get_vector_data()

    user_prompt = input("\nYour qestion: ") #
    print("Thinking...")

    # docs = vectorstore.similarity_search(user_prompt, k=3) # k=3 liefert die Top 3 Ergebnisse

    # for doc in docs:
    #     print(f"Inhalt: {doc.page_content}")
    #     print(f"Quelle: {doc.metadata}\n")

    # # Gibt Tupel aus (Dokument, Score) zurück
    # results = vectorstore.similarity_search_with_score(user_prompt, k=3)
    # for doc, score in results:
    #     print(f"Score: {score} - Content: {doc.page_content[:100]}...")

    # Retrieve
    retrieved_docs = retriever.invoke(user_prompt)

    context = "\n\n".join([doc.page_content for doc in retrieved_docs])

    # Augment
    prompt_template = f"""Answer the following question by taking your knowledge AND using the context:
    {context}
    Question: {user_prompt}
    """

    # Generate
    response = model.invoke(prompt_template)

    print("\nAnswer", response.content)


if __name__ == "__main__":
    #asyncio.run(setup_vector_table())
    #asyncio.run(seed_data())
    #asyncio.run(get_all_items())
    #asyncio.run(clean_table())
    create_vector_data()

    #user_query()