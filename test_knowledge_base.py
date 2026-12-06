
from app.services.knowledge_base import (
    load_knowledge_base,
    filter_structured_context,
    validate_citations
)

# 1. Membaca dataset
documents = load_knowledge_base()

print("TOTAL DOKUMEN:", len(documents))

# 2. Filter dokumen departemen Medis
result = filter_structured_context(documents, "Medis")

print("\nDOKUMEN AKTIF DEPARTEMEN MEDIS:")

for document in result:
    print(document["structured_context"])

# 3. Tes validasi citation
status, invalid_ids = validate_citations(
    ["MED-001#C1", "FAKE-999"],
    result
)

print("\nSTATUS CITATION:", status)
print("CITATION TIDAK VALID:", invalid_ids)


from app.services.knowledge_base import retrieve_by_question

print("\n===== TEST RETRIEVAL =====")

questions = [
    "Berapa lama penanganan pasien triase merah?",
    "Bagaimana prosedur jika sistem rekam medis EMR down?",
    "Apa hak perawat shift malam?"
]

for question in questions:
    results = retrieve_by_question(
        question,
        documents,
        top_k=2
    )

    print("\nPertanyaan:", question)

    for result in results:
        print(
            "Dokumen ditemukan:",
            result["doc_id"],
            "| Departemen:",
            result["department"]
        )
