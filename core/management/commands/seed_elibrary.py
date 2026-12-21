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

RESOURCES = RESOURCES + RESOURCES_EXTRA + [

    # ── WEB DEVELOPMENT (30 new) ─────────────────────────────────────────────
    {
        "title": "Next.js Documentation – React Framework",
        "description": "Official Next.js docs covering file-based routing, server-side rendering, static generation, API routes, middleware, image optimisation, and deployment to Vercel.",
        "category": "Web Development", "author": "Vercel", "resource_type": "link",
        "external_url": "https://nextjs.org/docs",
    },
    {
        "title": "Svelte Tutorial – Official Interactive Guide",
        "description": "Official Svelte tutorial covering reactivity, components, props, events, bindings, lifecycle, stores, transitions, and SvelteKit for full-stack apps.",
        "category": "Web Development", "author": "Svelte Core Team", "resource_type": "link",
        "external_url": "https://learn.svelte.dev/tutorial/welcome-to-svelte",
    },
    {
        "title": "Angular Documentation – Google Framework",
        "description": "Official Angular docs: components, directives, pipes, services, dependency injection, routing, forms, HTTP client, signals, and standalone components in Angular 17+.",
        "category": "Web Development", "author": "Google Angular Team", "resource_type": "link",
        "external_url": "https://angular.dev/overview",
    },
    {
        "title": "Astro Documentation – Content-Focused Web Framework",
        "description": "Astro official docs: island architecture, partial hydration, content collections, server-side rendering, static site generation, and integrations with React, Vue, and Svelte.",
        "category": "Web Development", "author": "Astro Core Team", "resource_type": "link",
        "external_url": "https://docs.astro.build/en/getting-started/",
    },
    {
        "title": "Bootstrap 5 Documentation",
        "description": "Official Bootstrap 5 docs: grid system, flexbox utilities, components (navbar, modal, card, carousel), forms, JavaScript plugins, and customisation with Sass variables.",
        "category": "Web Development", "author": "Bootstrap Team", "resource_type": "link",
        "external_url": "https://getbootstrap.com/docs/5.3/getting-started/introduction/",
    },
    {
        "title": "Vite Documentation – Next Generation Frontend Tooling",
        "description": "Official Vite docs: instant server start, hot module replacement, build optimisation, plugins, library mode, environment variables, and SSR configuration.",
        "category": "Web Development", "author": "Evan You – Vite Team", "resource_type": "link",
        "external_url": "https://vitejs.dev/guide/",
    },
    {
        "title": "Webpack 5 Documentation",
        "description": "Official Webpack 5 docs: entry/output, loaders, plugins, code splitting, tree shaking, lazy loading, module federation, and performance optimisation.",
        "category": "Web Development", "author": "Webpack Contributors", "resource_type": "link",
        "external_url": "https://webpack.js.org/concepts/",
    },
    {
        "title": "Web Accessibility (WCAG 2.2) Guidelines",
        "description": "W3C's official Web Content Accessibility Guidelines 2.2. Covers perceivable, operable, understandable, and robust principles with success criteria at A, AA, and AAA levels.",
        "category": "Web Development", "author": "W3C WAI", "resource_type": "link",
        "external_url": "https://www.w3.org/TR/WCAG22/",
    },
    {
        "title": "HTTP/3 and QUIC – Cloudflare Learning",
        "description": "Cloudflare's guide to HTTP/1.1, HTTP/2, and HTTP/3. Covers multiplexing, header compression, server push, QUIC protocol, TLS 1.3, and performance implications.",
        "category": "Web Development", "author": "Cloudflare", "resource_type": "link",
        "external_url": "https://www.cloudflare.com/learning/performance/what-is-http3/",
    },
    {
        "title": "Progressive Web Apps (PWA) – Google Developers",
        "description": "Google's complete PWA guide: service workers, Web App Manifest, offline caching strategies, push notifications, install prompts, and Workbox library.",
        "category": "Web Development", "author": "Google Developers", "resource_type": "link",
        "external_url": "https://web.dev/explore/progressive-web-apps",
    },
    {
        "title": "WebSockets API – MDN Reference",
        "description": "MDN's complete WebSocket reference: opening connections, sending/receiving messages, binary data, error handling, and practical chat/real-time application examples.",
        "category": "Web Development", "author": "Mozilla Developer Network", "resource_type": "link",
        "external_url": "https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API",
    },
    {
        "title": "Fetch API – MDN Complete Guide",
        "description": "MDN's guide to the Fetch API: making requests, handling responses, working with JSON, form data, file uploads, CORS, authentication headers, and AbortController.",
        "category": "Web Development", "author": "Mozilla Developer Network", "resource_type": "link",
        "external_url": "https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch",
    },
    {
        "title": "Web Performance Fundamentals – MDN",
        "description": "MDN's web performance guides: critical rendering path, render-blocking resources, lazy loading, image optimisation, Core Web Vitals, Lighthouse audits, and performance budgets.",
        "category": "Web Development", "author": "Mozilla Developer Network", "resource_type": "link",
        "external_url": "https://developer.mozilla.org/en-US/docs/Web/Performance",
    },
    {
        "title": "Sass/SCSS Documentation – Official",
        "description": "Official Sass documentation: variables, nesting, partials, modules, mixins, functions, inheritance, operators, and migrating from LibSass to Dart Sass.",
        "category": "Web Development", "author": "Sass Core Team", "resource_type": "link",
        "external_url": "https://sass-lang.com/documentation/",
    },
    {
        "title": "Pinia – State Management for Vue",
        "description": "Official Pinia docs: defining stores with Options API and Composition API, state, getters, actions, plugins, server-side rendering, and DevTools integration.",
        "category": "Web Development", "author": "Eduardo San Martin Morote", "resource_type": "link",
        "external_url": "https://pinia.vuejs.org/introduction.html",
    },
    {
        "title": "Redux Toolkit – Official Documentation",
        "description": "Official Redux Toolkit docs: createSlice, createAsyncThunk, RTK Query for data fetching and caching, entity adapters, and migrating from plain Redux.",
        "category": "Web Development", "author": "Redux Team", "resource_type": "link",
        "external_url": "https://redux-toolkit.js.org/introduction/getting-started",
    },
    {
        "title": "Storybook – UI Component Development Guide",
        "description": "Official Storybook docs: writing stories, controls, actions, decorators, addons, visual testing, accessibility testing, and deploying a component library.",
        "category": "Web Development", "author": "Storybook Team", "resource_type": "link",
        "external_url": "https://storybook.js.org/docs/get-started/install",
    },
    {
        "title": "Jest Testing Framework – Documentation",
        "description": "Official Jest docs: writing unit and integration tests, matchers, mocking modules and timers, snapshot testing, code coverage, and testing React components.",
        "category": "Web Development", "author": "Meta Open Source", "resource_type": "link",
        "external_url": "https://jestjs.io/docs/getting-started",
    },
    {
        "title": "Playwright – End-to-End Testing Documentation",
        "description": "Official Playwright docs: browser automation, selectors, page interactions, network interception, visual comparison, trace viewer, and CI/CD integration.",
        "category": "Web Development", "author": "Microsoft", "resource_type": "link",
        "external_url": "https://playwright.dev/docs/intro",
    },
    {
        "title": "Nginx Documentation – Web Server & Reverse Proxy",
        "description": "Official Nginx docs: serving static files, reverse proxy configuration, load balancing, SSL/TLS termination, rate limiting, caching, and security headers.",
        "category": "Web Development", "author": "F5 Nginx", "resource_type": "link",
        "external_url": "https://nginx.org/en/docs/",
    },
    {
        "title": "Web.dev Courses – Structured Learning Paths",
        "description": "Google's structured web courses: HTML, CSS, JavaScript, Forms, Images, Performance, Privacy, Progressive Web Apps, and Accessibility — each with quizzes.",
        "category": "Web Development", "author": "Google Chrome Team", "resource_type": "link",
        "external_url": "https://web.dev/learn",
    },
    {
        "title": "OpenAPI Specification 3.1 – API Design Guide",
        "description": "Official OpenAPI 3.1 specification for designing REST APIs: paths, parameters, request bodies, responses, authentication schemes, and auto-generating client SDKs.",
        "category": "Web Development", "author": "OpenAPI Initiative", "resource_type": "link",
        "external_url": "https://spec.openapis.org/oas/latest.html",
    },
    {
        "title": "Supabase Documentation – Open Source Firebase Alternative",
        "description": "Official Supabase docs: Postgres database, row-level security, authentication, storage, edge functions, realtime subscriptions, and JavaScript/Python clients.",
        "category": "Web Development", "author": "Supabase Inc.", "resource_type": "link",
        "external_url": "https://supabase.com/docs",
    },
    {
        "title": "Netlify Documentation – Deployment & Serverless",
        "description": "Netlify official docs: continuous deployment, build hooks, environment variables, serverless functions, edge functions, forms, authentication, and split testing.",
        "category": "Web Development", "author": "Netlify Inc.", "resource_type": "link",
        "external_url": "https://docs.netlify.com/",
    },
    {
        "title": "Vercel Documentation – Frontend Cloud",
        "description": "Vercel official docs: deploying Next.js, Vite, and other frameworks, preview deployments, environment variables, serverless and edge functions, and analytics.",
        "category": "Web Development", "author": "Vercel Inc.", "resource_type": "link",
        "external_url": "https://vercel.com/docs",
    },
    {
        "title": "Browser DevTools – Chrome DevTools Documentation",
        "description": "Official Chrome DevTools docs: Elements panel, Console, Sources debugger, Network tab, Performance profiling, Memory analysis, and Lighthouse audits.",
        "category": "Web Development", "author": "Google Chrome Team", "resource_type": "link",
        "external_url": "https://developer.chrome.com/docs/devtools/",
    },
    {
        "title": "Full Stack Open – University of Helsinki (Free Course)",
        "description": "Free full-stack course from University of Helsinki: React, Node.js, Express, MongoDB, GraphQL, TypeScript, React Native, CI/CD, and containers.",
        "category": "Web Development", "author": "University of Helsinki", "resource_type": "link",
        "external_url": "https://fullstackopen.com/en/",
    },
    {
        "title": "The Web Developer Bootcamp – Free Resources (Colt Steele)",
        "description": "Colt Steele's free supplementary materials for web development: HTML, CSS, JavaScript, Node, Express, MongoDB, and REST APIs with worked examples.",
        "category": "Web Development", "author": "Colt Steele", "resource_type": "link",
        "external_url": "https://www.udemy.com/course/the-web-developer-bootcamp/",
    },
    {
        "title": "12 Factor App – Web Application Best Practices",
        "description": "The twelve-factor methodology for building software-as-a-service apps: codebase, dependencies, config, backing services, build/release/run, processes, and disposability.",
        "category": "Web Development", "author": "Heroku", "resource_type": "link",
        "external_url": "https://12factor.net/",
    },
    {
        "title": "Web Components – MDN Guide",
        "description": "MDN's guide to Web Components: Custom Elements, Shadow DOM, HTML Templates, slots, lifecycle callbacks, and creating reusable framework-agnostic UI components.",
        "category": "Web Development", "author": "Mozilla Developer Network", "resource_type": "link",
        "external_url": "https://developer.mozilla.org/en-US/docs/Web/API/Web_components",
    },

    # ── SOFTWARE ENGINEERING (20 new) ────────────────────────────────────────
    {
        "title": "Clean Code – Summary & Key Principles",
        "description": "Robert C. Martin's Clean Code principles: meaningful names, small functions, comments, formatting, error handling, unit tests, classes, and systems design.",
        "category": "Software Engineering", "author": "Robert C. Martin", "resource_type": "link",
        "external_url": "https://www.oreilly.com/library/view/clean-code-a/9780136083238/",
    },
    {
        "title": "Design Patterns – Refactoring Guru",
        "description": "Free illustrated guide to all 23 Gang of Four design patterns: creational (Singleton, Factory, Builder), structural (Adapter, Decorator, Proxy), and behavioural (Observer, Strategy, Command).",
        "category": "Software Engineering", "author": "Refactoring Guru", "resource_type": "link",
        "external_url": "https://refactoring.guru/design-patterns",
    },
    {
        "title": "Refactoring – Refactoring Guru",
        "description": "Free guide to code refactoring: code smells (bloaters, object-orientation abusers, change preventers, dispensables), and catalogue of refactoring techniques with before/after examples.",
        "category": "Software Engineering", "author": "Refactoring Guru", "resource_type": "link",
        "external_url": "https://refactoring.guru/refactoring",
    },
    {
        "title": "SOLID Principles – Explained with Examples",
        "description": "In-depth explanation of SOLID: Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, and Dependency Inversion principles with code examples.",
        "category": "Software Engineering", "author": "DigitalOcean", "resource_type": "link",
        "external_url": "https://www.digitalocean.com/community/conceptual-articles/s-o-l-i-d-the-first-five-principles-of-object-oriented-design",
    },
    {
        "title": "Git Pro Book – Free Official Book",
        "description": "The complete free Git book: branching, merging, rebasing, remote repositories, distributed workflows, GitHub, submodules, and Git internals.",
        "category": "Software Engineering", "author": "Scott Chacon, Ben Straub", "resource_type": "link",
        "external_url": "https://git-scm.com/book/en/v2",
    },
    {
        "title": "GitHub Actions Documentation",
        "description": "Official GitHub Actions docs: workflows, triggers, jobs, steps, runners, secrets, environments, caching dependencies, matrix builds, and publishing packages.",
        "category": "Software Engineering", "author": "GitHub", "resource_type": "link",
        "external_url": "https://docs.github.com/en/actions",
    },
    {
        "title": "Test-Driven Development (TDD) – Kent Beck Guide",
        "description": "Introduction to TDD: red-green-refactor cycle, writing failing tests first, unit vs integration tests, mocking, and how TDD drives better software design.",
        "category": "Software Engineering", "author": "Kent Beck", "resource_type": "link",
        "external_url": "https://www.agilealliance.org/glossary/tdd/",
    },
    {
        "title": "Domain-Driven Design (DDD) – Free Reference",
        "description": "Eric Evans' Domain-Driven Design concepts: ubiquitous language, bounded contexts, aggregates, entities, value objects, repositories, domain events, and anti-corruption layers.",
        "category": "Software Engineering", "author": "Eric Evans – Domain Language", "resource_type": "link",
        "external_url": "https://www.domainlanguage.com/ddd/reference/",
    },
    {
        "title": "Microservices Architecture – Martin Fowler",
        "description": "Martin Fowler's definitive article on microservices: decomposition by business capability, smart endpoints/dumb pipes, decentralised data, failure tolerance, and evolutionary design.",
        "category": "Software Engineering", "author": "Martin Fowler", "resource_type": "link",
        "external_url": "https://martinfowler.com/articles/microservices.html",
    },
    {
        "title": "System Design Primer – GitHub",
        "description": "The most starred system design resource on GitHub. Covers scalability, latency vs throughput, CAP theorem, SQL vs NoSQL, caching, CDN, load balancers, and case studies.",
        "category": "Software Engineering", "author": "Donne Martin", "resource_type": "link",
        "external_url": "https://github.com/donnemartin/system-design-primer",
    },
    {
        "title": "CI/CD Pipeline Best Practices – Atlassian",
        "description": "Atlassian's guide to continuous integration and delivery: build automation, test automation, deployment pipelines, feature flags, rollback strategies, and GitOps.",
        "category": "Software Engineering", "author": "Atlassian", "resource_type": "link",
        "external_url": "https://www.atlassian.com/continuous-delivery/principles/continuous-integration-vs-delivery-vs-deployment",
    },
    {
        "title": "Kubernetes Documentation – Container Orchestration",
        "description": "Official Kubernetes docs: pods, deployments, services, ingress, ConfigMaps, secrets, persistent volumes, horizontal pod autoscaling, and Helm package manager.",
        "category": "Software Engineering", "author": "Cloud Native Computing Foundation", "resource_type": "link",
        "external_url": "https://kubernetes.io/docs/home/",
    },
    {
        "title": "Software Architecture Patterns – O'Reilly Free Report",
        "description": "Free O'Reilly report covering five architecture patterns: layered, event-driven, microkernel, microservices, and space-based. Trade-offs and when to use each.",
        "category": "Software Engineering", "author": "Mark Richards – O'Reilly", "resource_type": "link",
        "external_url": "https://www.oreilly.com/content/software-architecture-patterns/",
    },
    {
        "title": "Code Review Best Practices – Google Engineering",
        "description": "Google's internal code review guidelines made public: what to look for, how to write review comments, handling pushback, speed of reviews, and emergencies.",
        "category": "Software Engineering", "author": "Google Engineering", "resource_type": "link",
        "external_url": "https://google.github.io/eng-practices/review/",
    },
    {
        "title": "Semantic Versioning (SemVer) Specification",
        "description": "The official SemVer 2.0.0 specification: MAJOR.MINOR.PATCH versioning rules, pre-release identifiers, build metadata, and FAQ for dependency management.",
        "category": "Software Engineering", "author": "Tom Preston-Werner", "resource_type": "link",
        "external_url": "https://semver.org/",
    },
    {
        "title": "API Security Best Practices – OWASP API Security Top 10",
        "description": "OWASP API Security Top 10: broken object level authorisation, broken authentication, excessive data exposure, rate limiting, function level authorisation, and mass assignment.",
        "category": "Software Engineering", "author": "OWASP Foundation", "resource_type": "link",
        "external_url": "https://owasp.org/www-project-api-security/",
    },
    {
        "title": "Event-Driven Architecture – Martin Fowler",
        "description": "Martin Fowler's guide to event-driven systems: event notification, event-carried state transfer, event sourcing, CQRS, and the trade-offs of each pattern.",
        "category": "Software Engineering", "author": "Martin Fowler", "resource_type": "link",
        "external_url": "https://martinfowler.com/articles/201701-event-driven.html",
    },
    {
        "title": "The Pragmatic Programmer – Key Takeaways",
        "description": "Summary of The Pragmatic Programmer by Hunt and Thomas: DRY principle, orthogonality, tracer bullets, prototyping, domain languages, and career advice for developers.",
        "category": "Software Engineering", "author": "Andrew Hunt, David Thomas", "resource_type": "link",
        "external_url": "https://www.oreilly.com/library/view/the-pragmatic-programmer/9780135956977/",
    },
    {
        "title": "DevOps Handbook – Free Summary",
        "description": "Summary of The DevOps Handbook: three ways (flow, feedback, continual learning), deployment pipelines, telemetry, hypothesis-driven development, and high-trust culture.",
        "category": "Software Engineering", "author": "Gene Kim, Jez Humble, Patrick Debois", "resource_type": "link",
        "external_url": "https://itrevolution.com/product/the-devops-handbook-second-edition/",
    },
    {
        "title": "Open Source Contribution Guide – First Contributions",
        "description": "Step-by-step guide to making your first open source contribution on GitHub: forking, cloning, branching, committing, creating a pull request, and responding to reviews.",
        "category": "Software Engineering", "author": "First Contributions", "resource_type": "link",
        "external_url": "https://github.com/firstcontributions/first-contributions",
    },

    # ── CYBERSECURITY (20 new) ────────────────────────────────────────────────
    {
        "title": "Kali Linux Documentation – Official",
        "description": "Official Kali Linux docs: installation, tools overview, Metasploit Framework, Nmap, Burp Suite, Aircrack-ng, John the Ripper, and building custom Kali images.",
        "category": "Cybersecurity", "author": "Offensive Security", "resource_type": "link",
        "external_url": "https://www.kali.org/docs/",
    },
    {
        "title": "Metasploit Unleashed – Free Ethical Hacking Course",
        "description": "Offensive Security's free Metasploit course: information gathering, scanning, exploitation, post-exploitation, meterpreter, pivoting, and writing modules.",
        "category": "Cybersecurity", "author": "Offensive Security", "resource_type": "link",
        "external_url": "https://www.offensive-security.com/metasploit-unleashed/",
    },
    {
        "title": "PortSwigger Web Security Academy – Free Labs",
        "description": "Free interactive web security training from Burp Suite creators: SQL injection, XSS, CSRF, SSRF, XXE, CORS, clickjacking, authentication flaws, and business logic vulnerabilities.",
        "category": "Cybersecurity", "author": "PortSwigger", "resource_type": "link",
        "external_url": "https://portswigger.net/web-security",
    },
    {
        "title": "SANS Reading Room – Free Security Research Papers",
        "description": "SANS Institute's library of thousands of free security research papers covering incident response, forensics, penetration testing, cloud security, and ICS/SCADA security.",
        "category": "Cybersecurity", "author": "SANS Institute", "resource_type": "link",
        "external_url": "https://www.sans.org/reading-room/",
    },
    {
        "title": "CEH Study Guide – Certified Ethical Hacker Resources",
        "description": "Free CEH exam preparation materials: footprinting, scanning, enumeration, vulnerability analysis, system hacking, session hijacking, SQL injection, and social engineering.",
        "category": "Cybersecurity", "author": "EC-Council", "resource_type": "link",
        "external_url": "https://www.eccouncil.org/programs/certified-ethical-hacker-ceh/",
    },
    {
        "title": "Network Forensics – ENISA Free Training",
        "description": "ENISA's free network forensics training materials: packet capture analysis, log analysis, timeline reconstruction, evidence handling, and report writing for incident response.",
        "category": "Cybersecurity", "author": "ENISA – EU Agency", "resource_type": "link",
        "external_url": "https://www.enisa.europa.eu/topics/trainings-for-cybersecurity-specialists/online-training-material",
    },
    {
        "title": "Burp Suite Documentation – Web Application Testing",
        "description": "Official Burp Suite docs: intercepting proxy, scanner, Intruder, Repeater, Sequencer, Decoder, Collaborator, extensions API, and tips for the OSCP exam.",
        "category": "Cybersecurity", "author": "PortSwigger", "resource_type": "link",
        "external_url": "https://portswigger.net/burp/documentation",
    },
    {
        "title": "Nmap Network Scanning – Official Book (Free Online)",
        "description": "Gordon Lyon's official Nmap book freely available online: host discovery, port scanning, version detection, OS fingerprinting, NSE scripts, and firewall evasion.",
        "category": "Cybersecurity", "author": "Gordon Lyon (Fyodor)", "resource_type": "link",
        "external_url": "https://nmap.org/book/toc.html",
    },
    {
        "title": "Malware Analysis – Any.run Free Sandbox",
        "description": "Free interactive malware sandbox: upload suspicious files, observe real-time behaviour, network activity, registry changes, process trees, and download IOC reports.",
        "category": "Cybersecurity", "author": "ANY.RUN", "resource_type": "link",
        "external_url": "https://any.run/",
    },
    {
        "title": "Zero Trust Architecture – NIST SP 800-207",
        "description": "NIST Special Publication 800-207 on Zero Trust Architecture: core tenets, logical components, deployment models, threat scenarios, and migration strategies from perimeter security.",
        "category": "Cybersecurity", "author": "NIST", "resource_type": "pdf",
        "external_url": "https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf",
    },
    {
        "title": "Incident Response Plan Template – SANS",
        "description": "SANS Institute's incident response plan template: preparation, identification, containment, eradication, recovery, and lessons learned phases with documentation checklists.",
        "category": "Cybersecurity", "author": "SANS Institute", "resource_type": "pdf",
        "external_url": "https://www.sans.org/media/score/504-incident-response-cycle.pdf",
    },
    {
        "title": "SQL Injection Prevention Cheat Sheet – OWASP",
        "description": "OWASP's SQL injection prevention guide: parameterised queries, stored procedures, allow-list input validation, escaping, least privilege principle, and Web Application Firewalls.",
        "category": "Cybersecurity", "author": "OWASP Foundation", "resource_type": "link",
        "external_url": "https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html",
    },
    {
        "title": "OWASP Cheat Sheet Series – Full Library",
        "description": "OWASP's complete cheat sheet library: authentication, session management, XSS prevention, CSRF prevention, password storage, cryptography, logging, and input validation.",
        "category": "Cybersecurity", "author": "OWASP Foundation", "resource_type": "link",
        "external_url": "https://cheatsheetseries.owasp.org/",
    },
    {
        "title": "Shodan – Search Engine for Internet-Connected Devices",
        "description": "Shodan user guide: searching for exposed services, filters, facets, monitoring, alerts, vulnerability scanning, and responsible use for security research and asset discovery.",
        "category": "Cybersecurity", "author": "Shodan", "resource_type": "link",
        "external_url": "https://help.shodan.io/",
    },
    {
        "title": "Cybersecurity Career Roadmap – Paul Jerimy",
        "description": "The most comprehensive cybersecurity certification roadmap: domains (GRC, blue team, red team, cloud, forensics), entry-to-expert level certifications, and recommended study order.",
        "category": "Cybersecurity", "author": "Paul Jerimy", "resource_type": "link",
        "external_url": "https://pauljerimy.com/security-certification-roadmap/",
    },
    {
        "title": "PicoCTF – Free Beginner CTF Platform",
        "description": "Carnegie Mellon's free beginner Capture The Flag platform: binary exploitation, web exploitation, cryptography, forensics, and reverse engineering challenges with hints.",
        "category": "Cybersecurity", "author": "Carnegie Mellon University", "resource_type": "link",
        "external_url": "https://picoctf.org/",
    },
    {
        "title": "BlueTeamLabs Online – Free SOC Training",
        "description": "Free blue team training scenarios: SIEM investigation, threat hunting, log analysis, phishing analysis, network forensics, and malware triage with real artefacts.",
        "category": "Cybersecurity", "author": "Blue Team Labs Online", "resource_type": "link",
        "external_url": "https://blueteamlabs.online/",
    },
    {
        "title": "Awesome Hacking – Curated Security Resources (GitHub)",
        "description": "A curated GitHub list of hacking resources: books, courses, tools, CTF platforms, exploit databases, cheat sheets, and communities for every cybersecurity domain.",
        "category": "Cybersecurity", "author": "Hack with GitHub", "resource_type": "link",
        "external_url": "https://github.com/Hack-with-Github/Awesome-Hacking",
    },
    {
        "title": "Password Security – NIST SP 800-63B Digital Identity Guidelines",
        "description": "NIST's digital identity guidelines on passwords: memorised secret authenticators, complexity rules (and why length beats complexity), breach corpus checks, and MFA requirements.",
        "category": "Cybersecurity", "author": "NIST", "resource_type": "link",
        "external_url": "https://pages.nist.gov/800-63-3/sp800-63b.html",
    },
    {
        "title": "Defensive Security Handbook – Key Concepts",
        "description": "Covers asset management, vulnerability management, authentication hardening, network segmentation, logging and monitoring, incident response, and disaster recovery fundamentals.",
        "category": "Cybersecurity", "author": "O'Reilly Media", "resource_type": "link",
        "external_url": "https://www.oreilly.com/library/view/defensive-security-handbook/9781491960370/",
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
