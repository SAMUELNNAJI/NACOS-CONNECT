"""
Management command: seed_elibrary
Populates the e-library with real, freely accessible academic materials.
All URLs point to legitimate open-access resources (OpenStax, MIT OCW,
Project Gutenberg, W3Schools PDFs, official documentation, etc.).

Usage:
    python manage.py seed_elibrary
    python manage.py seed_elibrary --clear   # wipe existing seeded entries first
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

RESOURCES = [
    # ── PROGRAMMING & SOFTWARE ENGINEERING ──────────────────────────────────
    {
        "title": "Python for Everybody – Full Textbook (Dr. Chuck)",
        "description": (
            "A complete introduction to programming using Python 3. Covers variables, "
            "conditionals, loops, functions, files, lists, dictionaries, tuples, "
            "regular expressions, networked programs, and databases. Used in the "
            "University of Michigan Coursera specialisation."
        ),
        "category": "Programming",
        "author": "Dr. Charles Severance",
        "resource_type": "pdf",
        "external_url": "https://do1.dr-chuck.com/pythonlearn/EN_us/pythonlearn.pdf",
    },
    {
        "title": "Automate the Boring Stuff with Python (Full Online Book)",
        "description": (
            "Practical programming for total beginners. Covers web scraping, "
            "working with PDFs and Excel spreadsheets, scheduling tasks, "
            "sending emails, and automating keyboard and mouse control."
        ),
        "category": "Programming",
        "author": "Al Sweigart",
        "resource_type": "link",
        "external_url": "https://automatetheboringstuff.com/",
    },
    {
        "title": "Think Python: How to Think Like a Computer Scientist (2nd Ed.)",
        "description": (
            "Introduces computer science concepts using Python. Topics include "
            "functions, recursion, data structures, object-oriented programming, "
            "and algorithm analysis. Free PDF from Green Tea Press."
        ),
        "category": "Programming",
        "author": "Allen B. Downey",
        "resource_type": "pdf",
        "external_url": "https://greenteapress.com/thinkpython2/thinkpython2.pdf",
    },
    {
        "title": "Introduction to Java Programming (OpenStax)",
        "description": (
            "Comprehensive introduction to Java covering object-oriented principles, "
            "data structures, GUI programming, and exception handling. "
            "Peer-reviewed and freely available from OpenStax."
        ),
        "category": "Programming",
        "author": "Y. Daniel Liang",
        "resource_type": "link",
        "external_url": "https://openstax.org/books/introduction-python-programming/pages/1-introduction",
    },
    {
        "title": "The C Programming Language (K&R Reference)",
        "description": (
            "The classic reference for the C programming language by its creators. "
            "Covers the full language specification, standard library, and "
            "systems programming techniques."
        ),
        "category": "Programming",
        "author": "Brian W. Kernighan, Dennis M. Ritchie",
        "resource_type": "link",
        "external_url": "https://www.cs.princeton.edu/~bwk/cbook.html",
    },

    # ── DATA STRUCTURES & ALGORITHMS ────────────────────────────────────────
    {
        "title": "Data Structures and Algorithms – MIT OpenCourseWare 6.006",
        "description": (
            "Full MIT course materials: lecture notes, problem sets, and exams for "
            "Introduction to Algorithms. Topics include sorting, hashing, trees, "
            "dynamic programming, and graph algorithms."
        ),
        "category": "Data Structures & Algorithms",
        "author": "MIT OpenCourseWare",
        "resource_type": "link",
        "external_url": "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/",
    },
    {
        "title": "Open Data Structures (Free Textbook)",
        "description": (
            "A free, peer-reviewed textbook covering arrays, linked lists, skiplists, "
            "hash tables, binary search trees, heaps, sorting algorithms, and graphs. "
            "Available in PDF and online reading formats."
        ),
        "category": "Data Structures & Algorithms",
        "author": "Pat Morin",
        "resource_type": "pdf",
        "external_url": "https://opendatastructures.org/ods-python.pdf",
    },
    {
        "title": "Introduction to Algorithms – MIT Press (Lecture Slides)",
        "description": (
            "Official lecture slides for the CLRS textbook from MIT 6.046J. "
            "Covers divide-and-conquer, dynamic programming, greedy algorithms, "
            "amortised analysis, graph algorithms, and NP-completeness."
        ),
        "category": "Data Structures & Algorithms",
        "author": "Cormen, Leiserson, Rivest, Stein",
        "resource_type": "link",
        "external_url": "https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/",
    },

    # ── DATABASES ───────────────────────────────────────────────────────────
    {
        "title": "Database Design – 2nd Edition (Open Textbook Library)",
        "description": (
            "Covers the full database development lifecycle: entity-relationship "
            "modelling, normalisation, SQL, transactions, security, and NoSQL. "
            "Freely available under Creative Commons licence."
        ),
        "category": "Databases",
        "author": "Adrienne Watt, Nelson Eng",
        "resource_type": "link",
        "external_url": "https://opentextbc.ca/dbdesign01/",
    },
    {
        "title": "MySQL 8.0 Reference Manual (Official)",
        "description": (
            "The complete official reference for MySQL 8.0. Covers SQL syntax, "
            "storage engines, replication, partitioning, security, performance "
            "tuning, and the full function and operator reference."
        ),
        "category": "Databases",
        "author": "Oracle Corporation",
        "resource_type": "link",
        "external_url": "https://dev.mysql.com/doc/refman/8.0/en/",
    },
    {
        "title": "PostgreSQL 16 Documentation (Official)",
        "description": (
            "Official documentation for PostgreSQL 16. Includes SQL language "
            "reference, server administration, client interfaces, server "
            "programming, and internals."
        ),
        "category": "Databases",
        "author": "The PostgreSQL Global Development Group",
        "resource_type": "link",
        "external_url": "https://www.postgresql.org/docs/current/",
    },

    # ── NETWORKING ──────────────────────────────────────────────────────────
    {
        "title": "Computer Networking: A Top-Down Approach – Lecture Slides",
        "description": (
            "Lecture slides for the Kurose & Ross textbook, used in university "
            "networking courses worldwide. Covers application layer, transport, "
            "network, link layers, and wireless networks."
        ),
        "category": "Networking",
        "author": "James Kurose, Keith Ross",
        "resource_type": "link",
        "external_url": "https://gaia.cs.umass.edu/kurose_ross/online_lectures.htm",
    },
    {
        "title": "Introduction to Computer Networks – University of Washington",
        "description": (
            "Full course notes covering OSI and TCP/IP models, Ethernet, IP "
            "addressing, routing protocols (RIP, OSPF, BGP), TCP, DNS, HTTP, "
            "and network security basics."
        ),
        "category": "Networking",
        "author": "University of Washington CSE461",
        "resource_type": "link",
        "external_url": "https://courses.cs.washington.edu/courses/cse461/",
    },

    # ── OPERATING SYSTEMS ───────────────────────────────────────────────────
    {
        "title": "Operating Systems: Three Easy Pieces (Free Textbook)",
        "description": (
            "A freely available OS textbook covering virtualisation (processes, "
            "CPU scheduling, memory management), concurrency (threads, locks, "
            "condition variables), and persistence (file systems, I/O)."
        ),
        "category": "Operating Systems",
        "author": "Remzi H. Arpaci-Dusseau, Andrea C. Arpaci-Dusseau",
        "resource_type": "link",
        "external_url": "https://pages.cs.wisc.edu/~remzi/OSTEP/",
    },
    {
        "title": "The Linux Command Line (Full Book, Free PDF)",
        "description": (
            "A thorough guide to using the Linux command line. Covers the shell, "
            "file system navigation, text manipulation, shell scripting, "
            "processes, and system administration tasks."
        ),
        "category": "Operating Systems",
        "author": "William E. Shotts Jr.",
        "resource_type": "pdf",
        "external_url": "https://sourceforge.net/projects/linuxcommand/files/TLCL/19.01/TLCL-19.01.pdf/download",
    },

    # ── MATHEMATICS & STATISTICS ────────────────────────────────────────────
    {
        "title": "OpenStax Calculus Volume 1",
        "description": (
            "Full peer-reviewed calculus textbook. Covers functions, limits, "
            "derivatives, integration techniques, and applications. "
            "Free PDF and online reading from OpenStax."
        ),
        "category": "Mathematics",
        "author": "OpenStax",
        "resource_type": "link",
        "external_url": "https://openstax.org/books/calculus-volume-1/pages/1-introduction",
    },
    {
        "title": "OpenStax Introductory Statistics",
        "description": (
            "Covers sampling distributions, probability, hypothesis testing, "
            "confidence intervals, regression, chi-square, and ANOVA. "
            "Peer-reviewed and free from OpenStax."
        ),
        "category": "Mathematics",
        "author": "OpenStax",
        "resource_type": "link",
        "external_url": "https://openstax.org/books/introductory-statistics/pages/1-introduction",
    },
    {
        "title": "Linear Algebra – MIT OpenCourseWare 18.06",
        "description": (
            "Gilbert Strang's complete linear algebra course: lecture notes, "
            "problem sets, exams, and video lectures. Topics include matrices, "
            "vector spaces, eigenvalues, SVD, and applications."
        ),
        "category": "Mathematics",
        "author": "Prof. Gilbert Strang – MIT",
        "resource_type": "link",
        "external_url": "https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/",
    },

    # ── WEB DEVELOPMENT ─────────────────────────────────────────────────────
    {
        "title": "MDN Web Docs – Full HTML Reference",
        "description": (
            "Mozilla's comprehensive HTML reference. Covers every HTML element, "
            "attribute, semantic markup, accessibility (ARIA), and browser "
            "compatibility. The authoritative open web documentation."
        ),
        "category": "Web Development",
        "author": "Mozilla Developer Network",
        "resource_type": "link",
        "external_url": "https://developer.mozilla.org/en-US/docs/Web/HTML",
    },
    {
        "title": "MDN Web Docs – Full CSS Reference",
        "description": (
            "Complete CSS reference from Mozilla: properties, selectors, "
            "flexbox, grid, animations, media queries, custom properties, "
            "and browser compatibility tables."
        ),
        "category": "Web Development",
        "author": "Mozilla Developer Network",
        "resource_type": "link",
        "external_url": "https://developer.mozilla.org/en-US/docs/Web/CSS",
    },
    {
        "title": "MDN Web Docs – JavaScript Guide",
        "description": (
            "Mozilla's JavaScript guide covering grammar, data types, control "
            "flow, functions, closures, objects, prototypes, iterators, "
            "promises, async/await, and modules."
        ),
        "category": "Web Development",
        "author": "Mozilla Developer Network",
        "resource_type": "link",
        "external_url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
    },
    {
        "title": "Django 5.x Official Documentation",
        "description": (
            "The complete official Django documentation covering installation, "
            "models, views, templates, forms, authentication, the ORM, "
            "caching, security, testing, and deployment."
        ),
        "category": "Web Development",
        "author": "Django Software Foundation",
        "resource_type": "link",
        "external_url": "https://docs.djangoproject.com/en/stable/",
    },

    # ── CYBERSECURITY ───────────────────────────────────────────────────────
    {
        "title": "OWASP Top Ten 2021 – Web Application Security Risks",
        "description": (
            "The industry-standard awareness document for web application security. "
            "Covers the ten most critical security risks including injection, "
            "broken authentication, XSS, insecure design, and SSRF."
        ),
        "category": "Cybersecurity",
        "author": "OWASP Foundation",
        "resource_type": "pdf",
        "external_url": "https://owasp.org/www-project-top-ten/assets/PDF/OWASP_Top_10-2021-en.pdf",
    },
    {
        "title": "Introduction to Cybersecurity – NIST Framework",
        "description": (
            "NIST's Cybersecurity Framework 2.0: a voluntary framework of "
            "standards, guidelines, and best practices. Covers identify, "
            "protect, detect, respond, and recover functions."
        ),
        "category": "Cybersecurity",
        "author": "National Institute of Standards and Technology",
        "resource_type": "pdf",
        "external_url": "https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf",
    },

    # ── SOFTWARE ENGINEERING & PROJECT MANAGEMENT ───────────────────────────
    {
        "title": "Software Engineering – MIT OpenCourseWare 6.005",
        "description": (
            "MIT course on software construction: good code design, testing, "
            "specifications, abstract data types, concurrency, and version "
            "control. Full reading materials and problem sets available."
        ),
        "category": "Software Engineering",
        "author": "MIT OpenCourseWare",
        "resource_type": "link",
        "external_url": "https://ocw.mit.edu/courses/6-005-software-construction-spring-2016/",
    },
    {
        "title": "Agile Manifesto and Principles (Original Document)",
        "description": (
            "The original Agile Manifesto (2001) and its twelve principles. "
            "Essential reading for understanding iterative development, "
            "Scrum, Kanban, and modern software project management."
        ),
        "category": "Software Engineering",
        "author": "Kent Beck et al.",
        "resource_type": "link",
        "external_url": "https://agilemanifesto.org/",
    },
    {
        "title": "The Mythical Man-Month – Summary & Key Essays",
        "description": (
            "Frederick Brooks' classic essays on software project management. "
            "Key concepts: Brooks' Law, the second-system effect, and why "
            "adding manpower to a late project makes it later."
        ),
        "category": "Software Engineering",
        "author": "Frederick P. Brooks Jr.",
        "resource_type": "link",
        "external_url": "https://www.cs.drexel.edu/~yfcai/CS451/RequiredReadings/MythicalManMonth.pdf",
    },

    # ── ARTIFICIAL INTELLIGENCE & MACHINE LEARNING ──────────────────────────
    {
        "title": "Machine Learning – Stanford CS229 Lecture Notes",
        "description": (
            "Andrew Ng's comprehensive ML lecture notes from Stanford CS229. "
            "Covers supervised learning, unsupervised learning, neural networks, "
            "SVMs, reinforcement learning, and regularisation."
        ),
        "category": "AI & Machine Learning",
        "author": "Prof. Andrew Ng – Stanford University",
        "resource_type": "pdf",
        "external_url": "https://cs229.stanford.edu/main_notes.pdf",
    },
    {
        "title": "Deep Learning Book (Full Online Edition)",
        "description": (
            "The definitive textbook on deep learning by Goodfellow, Bengio, "
            "and Courville. Covers linear algebra, probability, optimisation, "
            "CNNs, RNNs, autoencoders, and generative models."
        ),
        "category": "AI & Machine Learning",
        "author": "Ian Goodfellow, Yoshua Bengio, Aaron Courville",
        "resource_type": "link",
        "external_url": "https://www.deeplearningbook.org/",
    },
    {
        "title": "Elements of AI – Free Online Course",
        "description": (
            "An introduction to AI for non-experts by the University of Helsinki "
            "and Reaktor. Covers what AI is, machine learning, neural networks, "
            "and societal implications. Certificate available."
        ),
        "category": "AI & Machine Learning",
        "author": "University of Helsinki & Reaktor",
        "resource_type": "link",
        "external_url": "https://www.elementsofai.com/",
    },

    # ── GENERAL COMPUTER SCIENCE ─────────────────────────────────────────────
    {
        "title": "CS50x – Harvard's Introduction to Computer Science",
        "description": (
            "Harvard's most popular course. Covers C, Python, SQL, HTML/CSS/JS, "
            "algorithms, memory, data structures, and a final project. "
            "Full lecture slides and problem sets freely available."
        ),
        "category": "General Computer Science",
        "author": "Prof. David J. Malan – Harvard University",
        "resource_type": "link",
        "external_url": "https://cs50.harvard.edu/x/",
    },
    {
        "title": "Structure and Interpretation of Computer Programs (SICP)",
        "description": (
            "The legendary MIT textbook on programming fundamentals using Scheme. "
            "Covers abstraction, recursion, modularity, interpreters, and "
            "metacircular evaluation. Full text freely available online."
        ),
        "category": "General Computer Science",
        "author": "Harold Abelson, Gerald Jay Sussman",
        "resource_type": "link",
        "external_url": "https://mitpress.mit.edu/sites/default/files/sicp/full-text/book/book.html",
    },
    {
        "title": "Computer Science Distilled (Sample Chapters PDF)",
        "description": (
            "A concise overview of computer science: logic, complexity, "
            "data structures, algorithms, databases, and computing paradigms. "
            "Ideal for revision and interview preparation."
        ),
        "category": "General Computer Science",
        "author": "Wladston Ferreira Filho",
        "resource_type": "link",
        "external_url": "https://code.energy/computer-science-distilled/",
    },

    # ── RESEARCH & ACADEMIC WRITING ─────────────────────────────────────────
    {
        "title": "Research Methods for Computer Science – Free Guide",
        "description": (
            "Practical guide to conducting computer science research: "
            "formulating research questions, literature reviews, experimental "
            "design, data analysis, and academic writing conventions."
        ),
        "category": "Research & Writing",
        "author": "University of Edinburgh",
        "resource_type": "pdf",
        "external_url": "https://homepages.inf.ed.ac.uk/bundy/how-tos/resfaq.pdf",
    },
    {
        "title": "IEEE Reference Guide – Citation Formatting",
        "description": (
            "Official IEEE guide to referencing journal articles, conference "
            "papers, books, standards, patents, online sources, and software. "
            "Essential for technical report and project writing."
        ),
        "category": "Research & Writing",
        "author": "IEEE",
        "resource_type": "pdf",
        "external_url": "https://ieeeauthorcenter.ieee.org/wp-content/uploads/IEEE-Reference-Guide.pdf",
    },
    {
        "title": "How to Write a Great Research Paper – Simon Peyton Jones",
        "description": (
            "A practical guide to writing clear, compelling computer science "
            "research papers. Covers structure, abstract writing, related work, "
            "presenting results, and responding to reviewers."
        ),
        "category": "Research & Writing",
        "author": "Simon Peyton Jones – Microsoft Research",
        "resource_type": "link",
        "external_url": "https://www.microsoft.com/en-us/research/academic-program/write-great-research-paper/",
    },
]


class Command(BaseCommand):
    help = "Seed the e-library with real open-access academic materials."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete all existing seeded resources before inserting.",
        )

    def handle(self, *args, **options):
        from core.models import LibraryResource

        if options["clear"]:
            deleted, _ = LibraryResource.objects.filter(author__in=[r["author"] for r in RESOURCES]).delete()
            self.stdout.write(self.style.WARNING(f"Deleted {deleted} existing seeded resources."))

        # Use the first superuser as uploader; fall back to first user; fail clearly if none.
        uploader = (
            User.objects.filter(is_superuser=True).order_by("id").first()
            or User.objects.order_by("id").first()
        )
        if not uploader:
            self.stderr.write(self.style.ERROR("No users exist. Create a user first with: python manage.py createsuperuser"))
            return

        created = 0
        skipped = 0
        for item in RESOURCES:
            _, was_created = LibraryResource.objects.get_or_create(
                title=item["title"],
                defaults={
                    "uploader": uploader,
                    "description": item["description"],
                    "category": item["category"],
                    "author": item["author"],
                    "resource_type": item["resource_type"],
                    "external_url": item["external_url"],
                },
            )
            if was_created:
                created += 1
            else:
                skipped += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. {created} resources added, {skipped} already existed."
            )
        )
