
from knowledge_db import initialize_database, get_connection

RECORDS = [
    {
        "subject": "Microcontrollers",
        "branch": "ECE",
        "topic": "8051 Microcontroller",
        "subtopic": "Introduction",
        "title": "8051 CPU architecture",
        "content": "The original 8051 is an 8-bit microcontroller core designed for control applications.",
        "keywords": "8051, 8-bit, CPU, microcontroller, architecture",
        "source_title": "Intel MCS-51 Microcontroller Family User's Manual",
        "source_url": "https://web.mit.edu/6.115/www/document/8051.pdf",
        "source_page": "9",
        "verification_status": "verified",
        "version": "1.0"
    },
    {
        "subject": "Microcontrollers",
        "branch": "ECE",
        "topic": "8051 Microcontroller",
        "subtopic": "Memory",
        "title": "8051 memory address spaces",
        "content": "The 8051 core supports separate program memory and data memory address spaces, each with a maximum address space of 64 KB.",
        "keywords": "8051, program memory, data memory, 64KB, address space",
        "source_title": "Intel MCS-51 Microcontroller Family User's Manual",
        "source_url": "https://web.mit.edu/6.115/www/document/8051.pdf",
        "source_page": "9",
        "verification_status": "verified",
        "version": "1.0"
    },
    {
        "subject": "Microcontrollers",
        "branch": "ECE",
        "topic": "8051 Microcontroller",
        "subtopic": "Memory",
        "title": "8051 internal memory",
        "content": "The original 8051 core includes 4 KB of on-chip program memory and 128 bytes of on-chip data RAM.",
        "keywords": "8051, internal memory, ROM, RAM, 4KB, 128 bytes",
        "source_title": "Intel MCS-51 Microcontroller Family User's Manual",
        "source_url": "https://web.mit.edu/6.115/www/document/8051.pdf",
        "source_page": "9",
        "verification_status": "verified",
        "version": "1.0"
    },
    {
        "subject": "Microcontrollers",
        "branch": "ECE",
        "topic": "8051 Microcontroller",
        "subtopic": "I/O Ports",
        "title": "8051 I/O lines",
        "content": "The 8051 core provides 32 bidirectional and individually addressable I/O lines.",
        "keywords": "8051, GPIO, I/O, ports, 32 lines",
        "source_title": "Intel MCS-51 Microcontroller Family User's Manual",
        "source_url": "https://web.mit.edu/6.115/www/document/8051.pdf",
        "source_page": "9",
        "verification_status": "verified",
        "version": "1.0"
    },
    {
        "subject": "Microcontrollers",
        "branch": "ECE",
        "topic": "8051 Microcontroller",
        "subtopic": "Timers and Counters",
        "title": "8051 timers",
        "content": "The original 8051 core contains two 16-bit timer/counters.",
        "keywords": "8051, timer, counter, 16-bit, timer 0, timer 1",
        "source_title": "Intel MCS-51 Microcontroller Family User's Manual",
        "source_url": "https://web.mit.edu/6.115/www/document/8051.pdf",
        "source_page": "9",
        "verification_status": "verified",
        "version": "1.0"
    },
    {
        "subject": "Microcontrollers",
        "branch": "ECE",
        "topic": "8051 Microcontroller",
        "subtopic": "Serial Communication",
        "title": "8051 UART",
        "content": "The 8051 core provides a full-duplex UART serial communication interface.",
        "keywords": "8051, UART, serial communication, full duplex, TXD, RXD",
        "source_title": "Intel MCS-51 Microcontroller Family User's Manual",
        "source_url": "https://web.mit.edu/6.115/www/document/8051.pdf",
        "source_page": "9",
        "verification_status": "verified",
        "version": "1.0"
    },
    {
        "subject": "Microcontrollers",
        "branch": "ECE",
        "topic": "8051 Microcontroller",
        "subtopic": "Interrupts",
        "title": "8051 interrupt structure",
        "content": "The 8051 core has six interrupt sources, five interrupt vectors, and two interrupt priority levels.",
        "keywords": "8051, interrupt, interrupt sources, vectors, priority",
        "source_title": "Intel MCS-51 Microcontroller Family User's Manual",
        "source_url": "https://web.mit.edu/6.115/www/document/8051.pdf",
        "source_page": "9",
        "verification_status": "verified",
        "version": "1.0"
    }
]


def seed_database():
    initialize_database()

    with get_connection() as db:
        for record in RECORDS:
            db.execute("""
                INSERT INTO knowledge_chunks (
                    subject, branch, topic, subtopic, title, content,
                    keywords, source_title, source_url, source_page,
                    verification_status, version
                )
                SELECT
                    :subject, :branch, :topic, :subtopic, :title, :content,
                    :keywords, :source_title, :source_url, :source_page,
                    :verification_status, :version
                WHERE NOT EXISTS (
                    SELECT 1 FROM knowledge_chunks
                    WHERE title = :title
                      AND source_title = :source_title
                      AND source_page = :source_page
                )
            """, record)

    print("8051 knowledge records added.")
    with get_connection() as db:
        count = db.execute("""
            SELECT COUNT(*) FROM knowledge_chunks
            WHERE topic = '8051 Microcontroller'
        """).fetchone()[0]
    print("Total 8051 records:", count)


if __name__ == "__main__":
    seed_database()
