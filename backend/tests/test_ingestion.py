from collections import Counter

from app.ingestion.repository import clone_repository
from app.ingestion.scanner import scan_repository
from app.ingestion.parser import parse_repository

    
def test_ingestion():

    url = "https://github.com/bottlepy/bottle"

    repository = clone_repository(url)

    print("\n--- REPOSITORY INFO ---")
    print(repository.model_dump_json(indent=2))

    files = scan_repository(
        repository.local_path
    )

    print("\n--- FILE STATISTICS ---")
    print("Total files:", len(files))

    print(
        "Total lines:",
        sum(file.total_lines for file in files)
    )

    print(
        "File types:",
        dict(Counter(
            file.extension for file in files
        ))
    )

    chunks = parse_repository(files)

    print("\n--- CHUNK STATISTICS ---")
    print("Total chunks:", len(chunks))

    print(
        "Chunk types:",
        dict(Counter(
            chunk.chunk_type for chunk in chunks
        ))
    )

    print("\n--- SAMPLE CHUNKS ---")

    function_chunks = [
        chunk for chunk in chunks
        if chunk.chunk_type == "function"
    ]

    for chunk in function_chunks[:3]:

        print(
            f"\n{chunk.file_path} "
            f"| Lines {chunk.start_line}-{chunk.end_line}"
        )

        print("Symbol:", chunk.symbol_name)
        print("Chunk ID:", chunk.chunk_id)
        print(chunk.content[:500])

    assert files, "No files discovered"
    assert chunks, "No chunks generated"
    assert function_chunks, "No functions discovered"

    # Verify that chunk content matches source lines.
    file_lookup = {
        file.file_path: file for file in files
    }

    for chunk in chunks:

        source = file_lookup[chunk.file_path]

        expected = "\n".join(
            source.content.splitlines()[
                chunk.start_line - 1:chunk.end_line
            ]
        )

        assert chunk.content == expected

    print("\nAll ingestion checks passed.")


if __name__ == "__main__":
    test_ingestion()