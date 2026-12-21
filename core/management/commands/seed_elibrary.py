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


RESOURCES_EXTRA = [

    # ── FRONTEND DEVELOPMENT ────────────────────────────────────────────────
    {
        "title": "The Odin Project – Full Stack Web Development (Free)",
        "description": (
            "A completely free, open-source curriculum covering HTML, CSS, "
            "JavaScript, React, Node.js, and databases from zero to job-ready. "
            "Project-based learning with an active community."
        ),
        "category": "Frontend Development",
        "author": "The Odin Project",
        "resource_type": "link",
        "external_url": "https://www.theodinproject.com/",
    },
    {
        "title": "CSS Tricks – Complete Guide to Flexbox",
        "description": (
            "The definitive visual guide to CSS Flexbox. Covers every property "
            "with live examples: flex-direction, flex-wrap, justify-content, "
            "align-items, align-self, flex-grow, flex-shrink, and flex-basis."
        ),
        "category": "Frontend Development",
        "author": "Chris Coyier – CSS-Tricks",
        "resource_type": "link",
        "external_url": "https://css-tricks.com/snippets/css/a-guide-to-flexbox/",
    },
    {
        "title": "CSS Tricks – Complete Guide to CSS Grid",
        "description": (
            "The most comprehensive CSS Grid reference on the web. Covers every "
            "grid property with visual diagrams: grid-template-columns, grid-area, "
            "auto-fill, auto-fit, minmax, and responsive layout patterns."
        ),
        "category": "Frontend Development",
        "author": "Chris House – CSS-Tricks",
        "resource_type": "link",
        "external_url": "https://css-tricks.com/snippets/css/complete-guide-grid/",
    },
    {
        "title": "React Official Documentation",
        "description": (
            "The official React documentation covering components, JSX, hooks "
            "(useState, useEffect, useContext, useRef), state management, "
            "performance optimisation, and the new React 18 concurrent features."
        ),
        "category": "Frontend Development",
        "author": "Meta – React Team",
        "resource_type": "link",
        "external_url": "https://react.dev/",
    },
    {
        "title": "Vue.js 3 Official Documentation",
        "description": (
            "Complete guide to Vue 3: Composition API, Options API, reactivity "
            "system, directives, components, routing with Vue Router, state "
            "management with Pinia, and server-side rendering."
        ),
        "category": "Frontend Development",
        "author": "Evan You – Vue.js Core Team",
        "resource_type": "link",
        "external_url": "https://vuejs.org/guide/introduction.html",
    },
    {
        "title": "JavaScript.info – The Modern JavaScript Tutorial",
        "description": (
            "A thorough and free tutorial covering JavaScript from fundamentals "
            "to advanced: prototypes, closures, async/await, generators, "
            "modules, DOM manipulation, events, and browser APIs."
        ),
        "category": "Frontend Development",
        "author": "Ilya Kantor",
        "resource_type": "link",
        "external_url": "https://javascript.info/",
    },
    {
        "title": "TypeScript Official Handbook",
        "description": (
            "Microsoft's official TypeScript handbook: basic types, interfaces, "
            "classes, generics, enums, decorators, utility types, and "
            "configuration. Essential for large-scale JavaScript projects."
        ),
        "category": "Frontend Development",
        "author": "Microsoft TypeScript Team",
        "resource_type": "link",
        "external_url": "https://www.typescriptlang.org/docs/handbook/intro.html",
    },
    {
        "title": "web.dev – Google's Web Performance & Best Practices",
        "description": (
            "Google's authoritative resource for web performance, accessibility, "
            "Progressive Web Apps, Core Web Vitals, and modern CSS/JS patterns. "
            "Includes measurement tools and guided learning paths."
        ),
        "category": "Frontend Development",
        "author": "Google Chrome Team",
        "resource_type": "link",
        "external_url": "https://web.dev/",
    },
    {
        "title": "Tailwind CSS Documentation",
        "description": (
            "Official Tailwind CSS docs covering utility classes, responsive "
            "design, dark mode, custom configuration, plugins, and JIT mode. "
            "The most popular utility-first CSS framework."
        ),
        "category": "Frontend Development",
        "author": "Adam Wathan – Tailwind Labs",
        "resource_type": "link",
        "external_url": "https://tailwindcss.com/docs",
    },
    {
        "title": "Frontend Masters – Free Bootcamp (HTML, CSS, JS)",
        "description": (
            "Frontend Masters' free bootcamp covering HTML fundamentals, "
            "CSS layouts, JavaScript programming, and web accessibility. "
            "Professional instructors, free to access."
        ),
        "category": "Frontend Development",
        "author": "Frontend Masters",
        "resource_type": "link",
        "external_url": "https://frontendmasters.com/bootcamp/",
    },

    # ── BACKEND DEVELOPMENT ─────────────────────────────────────────────────
    {
        "title": "Node.js Official Documentation",
        "description": (
            "The complete Node.js API reference covering modules, file system, "
            "HTTP, streams, events, buffers, child processes, clusters, "
            "crypto, and performance hooks."
        ),
        "category": "Backend Development",
        "author": "OpenJS Foundation",
        "resource_type": "link",
        "external_url": "https://nodejs.org/en/docs/",
    },
    {
        "title": "Express.js Official Guide",
        "description": (
            "Official Express 4.x guide: routing, middleware, error handling, "
            "template engines, static files, database integration, and "
            "production best practices."
        ),
        "category": "Backend Development",
        "author": "OpenJS Foundation",
        "resource_type": "link",
        "external_url": "https://expressjs.com/en/guide/routing.html",
    },
    {
        "title": "FastAPI Documentation – Modern Python Web Framework",
        "description": (
            "FastAPI official docs covering path operations, request bodies, "
            "query parameters, dependency injection, authentication, "
            "background tasks, WebSockets, and OpenAPI auto-documentation."
        ),
        "category": "Backend Development",
        "author": "Sebastián Ramírez",
        "resource_type": "link",
        "external_url": "https://fastapi.tiangolo.com/",
    },
    {
        "title": "REST API Design – Best Practices Guide",
        "description": (
            "Microsoft's REST API guidelines covering naming conventions, "
            "versioning, error responses, pagination, filtering, sorting, "
            "HATEOAS, and authentication patterns."
        ),
        "category": "Backend Development",
        "author": "Microsoft",
        "resource_type": "link",
        "external_url": "https://github.com/microsoft/api-guidelines/blob/vNext/azure/Guidelines.md",
    },
    {
        "title": "Flask Documentation – Lightweight Python Web Framework",
        "description": (
            "Official Flask documentation: application factory, blueprints, "
            "request/response objects, templating with Jinja2, extensions, "
            "testing, and deployment to production."
        ),
        "category": "Backend Development",
        "author": "Pallets Projects",
        "resource_type": "link",
        "external_url": "https://flask.palletsprojects.com/",
    },
    {
        "title": "Laravel Documentation – PHP Web Framework",
        "description": (
            "Official Laravel docs covering routing, controllers, Eloquent ORM, "
            "Blade templating, authentication, queues, broadcasting, "
            "and deployment. The most popular PHP framework."
        ),
        "category": "Backend Development",
        "author": "Taylor Otwell – Laravel",
        "resource_type": "link",
        "external_url": "https://laravel.com/docs",
    },
    {
        "title": "GraphQL Official Introduction & Best Practices",
        "description": (
            "GraphQL Foundation introduction covering queries, mutations, "
            "subscriptions, schema design, resolvers, authentication, "
            "pagination, and performance considerations."
        ),
        "category": "Backend Development",
        "author": "GraphQL Foundation",
        "resource_type": "link",
        "external_url": "https://graphql.org/learn/",
    },
    {
        "title": "Docker Official Getting Started Guide",
        "description": (
            "Official Docker documentation: containers, images, Dockerfile, "
            "Docker Compose, volumes, networking, multi-stage builds, "
            "and deploying containerised applications."
        ),
        "category": "Backend Development",
        "author": "Docker Inc.",
        "resource_type": "link",
        "external_url": "https://docs.docker.com/get-started/",
    },
    {
        "title": "Redis Documentation – In-Memory Data Store",
        "description": (
            "Official Redis docs covering strings, hashes, lists, sets, sorted "
            "sets, pub/sub, streams, transactions, Lua scripting, persistence, "
            "replication, and clustering."
        ),
        "category": "Backend Development",
        "author": "Redis Ltd.",
        "resource_type": "link",
        "external_url": "https://redis.io/docs/",
    },
    {
        "title": "JWT.io – JSON Web Tokens Introduction",
        "description": (
            "Auth0's comprehensive guide to JSON Web Tokens: structure, "
            "signing algorithms (HS256, RS256), claims, token expiry, "
            "refresh tokens, and security best practices."
        ),
        "category": "Backend Development",
        "author": "Auth0",
        "resource_type": "link",
        "external_url": "https://jwt.io/introduction",
    },

    # ── MOBILE APP DEVELOPMENT ──────────────────────────────────────────────
    {
        "title": "Android Developer Documentation – Official",
        "description": (
            "Google's official Android development docs: Activity lifecycle, "
            "Jetpack Compose, ViewModels, Room database, Retrofit, WorkManager, "
            "notifications, permissions, and Play Store publishing."
        ),
        "category": "Mobile App Development",
        "author": "Google Android Team",
        "resource_type": "link",
        "external_url": "https://developer.android.com/docs",
    },
    {
        "title": "iOS Developer Documentation – Swift & SwiftUI",
        "description": (
            "Apple's official Swift and SwiftUI documentation covering views, "
            "state management, navigation, data flow, animations, networking "
            "with URLSession, CoreData, and App Store submission."
        ),
        "category": "Mobile App Development",
        "author": "Apple Developer",
        "resource_type": "link",
        "external_url": "https://developer.apple.com/documentation/swiftui",
    },
    {
        "title": "Flutter Documentation – Cross-Platform Apps",
        "description": (
            "Google's Flutter official docs: widgets, layouts, navigation, "
            "state management (Bloc, Provider, Riverpod), animations, "
            "platform channels, and publishing to Android and iOS."
        ),
        "category": "Mobile App Development",
        "author": "Google Flutter Team",
        "resource_type": "link",
        "external_url": "https://docs.flutter.dev/",
    },
    {
        "title": "React Native Documentation",
        "description": (
            "Official React Native docs covering core components, navigation "
            "with React Navigation, networking, storage, animations, "
            "native modules, and testing."
        ),
        "category": "Mobile App Development",
        "author": "Meta – React Native Team",
        "resource_type": "link",
        "external_url": "https://reactnative.dev/docs/getting-started",
    },
    {
        "title": "Kotlin for Android – Official Guide",
        "description": (
            "JetBrains' official Kotlin guide for Android: coroutines, Flow, "
            "data classes, sealed classes, extension functions, null safety, "
            "and idiomatic Kotlin patterns for Android development."
        ),
        "category": "Mobile App Development",
        "author": "JetBrains",
        "resource_type": "link",
        "external_url": "https://kotlinlang.org/docs/android-overview.html",
    },
    {
        "title": "Dart Programming Language Tour",
        "description": (
            "Official Dart language tour covering variables, built-in types, "
            "functions, classes, generics, async/await, streams, isolates, "
            "and null safety. Essential foundation for Flutter development."
        ),
        "category": "Mobile App Development",
        "author": "Google Dart Team",
        "resource_type": "link",
        "external_url": "https://dart.dev/language",
    },
    {
        "title": "Mobile UI Design Patterns – Material Design 3",
        "description": (
            "Google's Material Design 3 guidelines: colour system, typography, "
            "component library, motion, adaptive layouts for different screen "
            "sizes, and accessibility guidelines."
        ),
        "category": "Mobile App Development",
        "author": "Google Material Design Team",
        "resource_type": "link",
        "external_url": "https://m3.material.io/",
    },
    {
        "title": "Firebase Documentation – Mobile & Web Backend",
        "description": (
            "Google Firebase full docs: Authentication, Firestore, Realtime "
            "Database, Cloud Storage, Cloud Functions, FCM push notifications, "
            "Analytics, Crashlytics, and Remote Config."
        ),
        "category": "Mobile App Development",
        "author": "Google Firebase Team",
        "resource_type": "link",
        "external_url": "https://firebase.google.com/docs",
    },
    {
        "title": "Expo Documentation – React Native Toolchain",
        "description": (
            "Expo official docs for building, running, and deploying React "
            "Native apps: Expo Router, EAS Build, EAS Submit, OTA updates, "
            "device APIs, and managed workflow."
        ),
        "category": "Mobile App Development",
        "author": "Expo Team",
        "resource_type": "link",
        "external_url": "https://docs.expo.dev/",
    },

    # ── CYBERSECURITY (expanded) ─────────────────────────────────────────────
    {
        "title": "TryHackMe – Free Cybersecurity Learning Path",
        "description": (
            "Hands-on cybersecurity training rooms covering networking basics, "
            "Linux fundamentals, web hacking, privilege escalation, Active "
            "Directory attacks, forensics, and malware analysis."
        ),
        "category": "Cybersecurity",
        "author": "TryHackMe",
        "resource_type": "link",
        "external_url": "https://tryhackme.com/paths",
    },
    {
        "title": "Hack The Box – Academy Free Modules",
        "description": (
            "Hack The Box Academy free tier: web application attacks, SQL "
            "injection, XSS, file inclusion, authentication bypass, "
            "network enumeration, and introduction to penetration testing."
        ),
        "category": "Cybersecurity",
        "author": "Hack The Box",
        "resource_type": "link",
        "external_url": "https://academy.hackthebox.com/catalogue",
    },
    {
        "title": "OWASP Web Security Testing Guide (WSTG)",
        "description": (
            "OWASP's comprehensive testing guide for web application security. "
            "Covers information gathering, configuration testing, authentication, "
            "authorisation, session management, input validation, and cryptography."
        ),
        "category": "Cybersecurity",
        "author": "OWASP Foundation",
        "resource_type": "link",
        "external_url": "https://owasp.org/www-project-web-security-testing-guide/",
    },
    {
        "title": "CompTIA Security+ Study Guide (Free Resources)",
        "description": (
            "Free study resources for CompTIA Security+ covering threats, "
            "attacks and vulnerabilities, technologies and tools, architecture, "
            "identity management, cryptography, and risk management."
        ),
        "category": "Cybersecurity",
        "author": "Professor Messer",
        "resource_type": "link",
        "external_url": "https://www.professormesser.com/security-plus/sy0-701/sy0-701-video/sy0-701-comptia-security-plus-course/",
    },
    {
        "title": "Cryptography I – Stanford Online Course (Free Audit)",
        "description": (
            "Dan Boneh's Stanford cryptography course: stream and block ciphers, "
            "message integrity, authenticated encryption, public key cryptography, "
            "digital signatures, and TLS/SSL protocols."
        ),
        "category": "Cybersecurity",
        "author": "Prof. Dan Boneh – Stanford University",
        "resource_type": "link",
        "external_url": "https://www.coursera.org/learn/crypto",
    },
    {
        "title": "Penetration Testing Execution Standard (PTES)",
        "description": (
            "The industry standard for penetration testing methodology: "
            "pre-engagement, intelligence gathering, threat modelling, "
            "vulnerability analysis, exploitation, post exploitation, and reporting."
        ),
        "category": "Cybersecurity",
        "author": "PTES Technical Guidelines",
        "resource_type": "link",
        "external_url": "http://www.pentest-standard.org/index.php/Main_Page",
    },
    {
        "title": "MITRE ATT&CK Framework",
        "description": (
            "A globally accessible knowledge base of adversary tactics and "
            "techniques based on real-world observations. Used for threat "
            "modelling, red team operations, and SOC detection development."
        ),
        "category": "Cybersecurity",
        "author": "MITRE Corporation",
        "resource_type": "link",
        "external_url": "https://attack.mitre.org/",
    },
    {
        "title": "Linux Privilege Escalation Guide – GTFOBins",
        "description": (
            "A curated list of Unix binaries that can be used to bypass local "
            "security restrictions and escalate privileges. Essential reference "
            "for CTF competitions and penetration testing."
        ),
        "category": "Cybersecurity",
        "author": "GTFOBins Contributors",
        "resource_type": "link",
        "external_url": "https://gtfobins.github.io/",
    },
    {
        "title": "Cybersecurity & Infrastructure Security Agency – Free Resources",
        "description": (
            "CISA's free cybersecurity resources: incident response guides, "
            "vulnerability management, ransomware defence, industrial control "
            "systems security, and the Known Exploited Vulnerabilities catalogue."
        ),
        "category": "Cybersecurity",
        "author": "CISA – US Government",
        "resource_type": "link",
        "external_url": "https://www.cisa.gov/resources-tools/resources",
    },
    {
        "title": "Wireshark User Guide – Network Packet Analysis",
        "description": (
            "Official Wireshark documentation: capturing packets, display "
            "filters, protocol dissectors, following streams, decrypting TLS, "
            "statistics, and exporting data for analysis."
        ),
        "category": "Cybersecurity",
        "author": "Wireshark Foundation",
        "resource_type": "link",
        "external_url": "https://www.wireshark.org/docs/wsug_html_chunked/",
    },

    # ── AI & MACHINE LEARNING (expanded) ────────────────────────────────────
    {
        "title": "fast.ai – Practical Deep Learning for Coders (Free Course)",
        "description": (
            "Jeremy Howard's top-down deep learning course: image classification, "
            "NLP, tabular data, collaborative filtering, and deploying models. "
            "Free Jupyter notebooks and videos."
        ),
        "category": "AI & Machine Learning",
        "author": "Jeremy Howard – fast.ai",
        "resource_type": "link",
        "external_url": "https://course.fast.ai/",
    },
    {
        "title": "Scikit-learn Documentation – Machine Learning in Python",
        "description": (
            "Official scikit-learn docs: classification, regression, clustering, "
            "dimensionality reduction, model selection, preprocessing pipelines, "
            "and cross-validation. The go-to ML library for Python."
        ),
        "category": "AI & Machine Learning",
        "author": "Scikit-learn Developers",
        "resource_type": "link",
        "external_url": "https://scikit-learn.org/stable/user_guide.html",
    },
    {
        "title": "TensorFlow Official Tutorials",
        "description": (
            "Google's TensorFlow tutorials: beginner and advanced guides, "
            "Keras sequential and functional API, CNNs, RNNs, transfer learning, "
            "text classification, and TensorFlow Lite for mobile."
        ),
        "category": "AI & Machine Learning",
        "author": "Google Brain Team",
        "resource_type": "link",
        "external_url": "https://www.tensorflow.org/tutorials",
    },
    {
        "title": "PyTorch Official Tutorials",
        "description": (
            "Official PyTorch tutorials: tensors, autograd, neural network "
            "building blocks, training loops, CNNs, transfer learning, "
            "sequence models, and deploying with TorchServe."
        ),
        "category": "AI & Machine Learning",
        "author": "Meta AI – PyTorch Team",
        "resource_type": "link",
        "external_url": "https://pytorch.org/tutorials/",
    },
    {
        "title": "Hugging Face Course – NLP & Transformers (Free)",
        "description": (
            "Hugging Face's free NLP course: Transformer architecture, BERT, "
            "GPT-2, fine-tuning pre-trained models, text classification, "
            "named entity recognition, question answering, and Datasets library."
        ),
        "category": "AI & Machine Learning",
        "author": "Hugging Face",
        "resource_type": "link",
        "external_url": "https://huggingface.co/learn/nlp-course/chapter1/1",
    },
    {
        "title": "Google Machine Learning Crash Course (Free)",
        "description": (
            "Google's free ML crash course: linear regression, logistic "
            "regression, neural networks, embeddings, CNNs, feature engineering, "
            "regularisation, and responsible AI practices."
        ),
        "category": "AI & Machine Learning",
        "author": "Google",
        "resource_type": "link",
        "external_url": "https://developers.google.com/machine-learning/crash-course",
    },
    {
        "title": "Kaggle Learn – Free Micro-Courses in ML & Data Science",
        "description": (
            "Kaggle's free micro-courses: Python, Pandas, machine learning "
            "intro, intermediate ML, data visualisation, feature engineering, "
            "deep learning, NLP, and geospatial analysis."
        ),
        "category": "AI & Machine Learning",
        "author": "Kaggle",
        "resource_type": "link",
        "external_url": "https://www.kaggle.com/learn",
    },
    {
        "title": "Andrej Karpathy – Neural Networks: Zero to Hero",
        "description": (
            "Andrej Karpathy's YouTube series building neural networks from "
            "scratch: backpropagation, micrograd, makemore, GPT-2 from scratch, "
            "and tokenisation. Highly recommended for deep understanding."
        ),
        "category": "AI & Machine Learning",
        "author": "Andrej Karpathy",
        "resource_type": "link",
        "external_url": "https://karpathy.ai/zero-to-hero.html",
    },
    {
        "title": "Pandas Documentation – Data Analysis in Python",
        "description": (
            "Official Pandas docs: DataFrame and Series operations, indexing, "
            "groupby, merging, reshaping, time series, plotting, and "
            "performance tips for large datasets."
        ),
        "category": "AI & Machine Learning",
        "author": "Pandas Development Team",
        "resource_type": "link",
        "external_url": "https://pandas.pydata.org/docs/user_guide/index.html",
    },
    {
        "title": "Matplotlib & Seaborn – Data Visualisation Guide",
        "description": (
            "Official Matplotlib tutorials and Seaborn gallery: line plots, "
            "scatter plots, histograms, heatmaps, pair plots, regression plots, "
            "subplots, and publication-quality figure styling."
        ),
        "category": "AI & Machine Learning",
        "author": "Matplotlib & Seaborn Projects",
        "resource_type": "link",
        "external_url": "https://seaborn.pydata.org/tutorial.html",
    },

    # ── NETWORKING (expanded) ────────────────────────────────────────────────
    {
        "title": "Cisco Networking Academy – Free Networking Courses",
        "description": (
            "Cisco's free online courses: Introduction to Networks, Switching "
            "and Routing, Network Security, IoT, and Cybersecurity Essentials. "
            "Certificates of completion available."
        ),
        "category": "Networking",
        "author": "Cisco Networking Academy",
        "resource_type": "link",
        "external_url": "https://www.netacad.com/courses/networking",
    },
    {
        "title": "TCP/IP Illustrated Vol. 1 – Summary & Chapter Notes",
        "description": (
            "Chapter-by-chapter notes for W. Richard Stevens' TCP/IP Illustrated. "
            "Covers ARP, IP, ICMP, UDP, TCP three-way handshake, congestion "
            "control, DNS, HTTP, FTP, and SMTP protocols."
        ),
        "category": "Networking",
        "author": "W. Richard Stevens",
        "resource_type": "link",
        "external_url": "https://www.oreilly.com/library/view/tcpip-illustrated-volume/9780132808200/",
    },
    {
        "title": "RFC 791 – Internet Protocol (IP) Specification",
        "description": (
            "The original IETF RFC defining the Internet Protocol (IPv4). "
            "Covers datagram structure, addressing, fragmentation, TTL, "
            "routing, and the IP header format. Foundational reading."
        ),
        "category": "Networking",
        "author": "IETF",
        "resource_type": "link",
        "external_url": "https://www.rfc-editor.org/rfc/rfc791",
    },
    {
        "title": "IPv6 Fundamentals – Free Cisco Press Chapter",
        "description": (
            "Introduction to IPv6: address types (unicast, multicast, anycast), "
            "address notation, header structure, NDP replacing ARP, "
            "SLAAC, DHCPv6, and migration strategies from IPv4."
        ),
        "category": "Networking",
        "author": "Cisco Press",
        "resource_type": "link",
        "external_url": "https://www.ciscopress.com/articles/article.asp?p=2803866",
    },
    {
        "title": "Subnetting Practice & CIDR Calculator",
        "description": (
            "Interactive subnetting practice tool with worked examples: "
            "binary conversion, subnet masks, CIDR notation, network/broadcast "
            "addresses, host ranges, and VLSM design exercises."
        ),
        "category": "Networking",
        "author": "Subnet Online",
        "resource_type": "link",
        "external_url": "https://subnettingpractice.com/",
    },
    {
        "title": "Wireshark Network Analysis – Video Course (Free)",
        "description": (
            "Chris Greer's free Wireshark course on YouTube: capturing live "
            "traffic, using display and capture filters, analysing TCP, "
            "HTTP, DNS, and TLS handshakes, and troubleshooting latency."
        ),
        "category": "Networking",
        "author": "Chris Greer – Packet Pioneer",
        "resource_type": "link",
        "external_url": "https://www.youtube.com/playlist?list=PLW8bTPfXNGdC5Co0VnBK1yVzAwSSphzpJ",
    },
    {
        "title": "BGP Routing & Internet Architecture – RIPE NCC",
        "description": (
            "RIPE NCC's free materials on BGP: autonomous systems, route "
            "advertisements, path attributes, route selection, peering vs "
            "transit, and internet exchange points (IXPs)."
        ),
        "category": "Networking",
        "author": "RIPE NCC",
        "resource_type": "link",
        "external_url": "https://www.ripe.net/support/training/learn-online/",
    },
    {
        "title": "Network+ Study Guide – CompTIA (Free Resources)",
        "description": (
            "Professor Messer's free CompTIA Network+ course covering network "
            "topologies, TCP/IP model, cabling, switching, routing, wireless, "
            "cloud, virtualisation, security, and troubleshooting."
        ),
        "category": "Networking",
        "author": "Professor Messer",
        "resource_type": "link",
        "external_url": "https://www.professormesser.com/network-plus/n10-008/n10-008-video/n10-008-training-course/",
    },
    {
        "title": "Software-Defined Networking (SDN) – MIT OCW",
        "description": (
            "MIT course materials on SDN: OpenFlow protocol, control plane "
            "separation, network virtualisation, NFV, data centre networking, "
            "and programmable networks with P4."
        ),
        "category": "Networking",
        "author": "MIT OpenCourseWare",
        "resource_type": "link",
        "external_url": "https://ocw.mit.edu/courses/6-829-computer-networks-fall-2002/",
    },
    {
        "title": "DNS & How the Internet Works – Cloudflare Learning",
        "description": (
            "Cloudflare's free learning centre explaining DNS resolution, "
            "recursive vs authoritative resolvers, TTL, DNS record types "
            "(A, AAAA, MX, CNAME, TXT), DNSSEC, and DoH/DoT."
        ),
        "category": "Networking",
        "author": "Cloudflare",
        "resource_type": "link",
        "external_url": "https://www.cloudflare.com/learning/dns/what-is-dns/",
    },
]

RESOURCES = RESOURCES + RESOURCES_EXTRA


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
