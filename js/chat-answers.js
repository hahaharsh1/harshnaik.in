/* ==========================================================================
   Chat settings and prewritten answers
   This is the file to edit when you want to change what the chat says.
   ========================================================================== */

/**
 * AI chat endpoint.
 * Paste your Cloudflare Worker URL here once it is deployed (see SETUP.md),
 * e.g. "https://harsh-chat.your-name.workers.dev".
 * Leave it empty and the chat uses only the prewritten answers below.
 */
const CHAT_API = "https://harsh-chat.harsh-chat.workers.dev";

/** First message Harsh sends when the page loads. */
const CHAT_GREETING = "Hey, I’m Harsh. Ask me anything about my work, or tap a question below.";

/** Reply used when a typed question matches none of the keywords below. */
const CHAT_FALLBACK =
  "Good question! I can only answer the basics right now. Try one of the questions below, or email me at harshashoknaik@gmail.com.";

/**
 * Prewritten answers.
 *   question: the text of the tappable button under the chat
 *   keywords: if a typed question contains any of these, this answer is used
 *             (the answer with the most matching keywords wins)
 *   answer:   what Harsh replies
 *   button:   true = show as a suggested question, false = only answers typed questions
 * To add a new one, copy a block, paste it in, and change the fields.
 */
const CHAT_ANSWERS = [
  {
    question: "What do you do?",
    keywords: ["what do you do", "job", "role", "work", "current", "zeus", "position", "company"],
    answer: "I'm a Software Engineer at Zeus Systems in Mumbai, which builds learning and content platforms (LMS and CMS) for companies worldwide. I own features end to end, from planning to delivery, and help guide junior developers along the way.",
    button: true,
  },
  {
    question: "Biggest wins?",
    keywords: ["win", "proud", "achiev", "impact", "best work", "accomplish"],
    answer: "Three I'm proud of: a Rust + OAuth2 auth service that cut authorization downtime by 40%, agentic AI workflows (Copilot, Figma MCP) that cut dev time by up to 90%, and 100+ bugs fixed across the stack.",
    button: true,
  },
  {
    question: "What's your stack?",
    keywords: ["stack", "skill", "tech", "language", "framework", "tool", "rust", "angular", ".net", "node", "sql", "mongo", "redis", "docker", "elastic", "rabbit"],
    answer: "Rust, .NET, Node.js and Angular. SQL, MongoDB, DynamoDB and Redis for data. Elasticsearch, RabbitMQ, Docker and Grafana around them. Backend is where I'm happiest: scaling systems and writing code that can be reused.",
    button: true,
  },
  {
    question: "What are you looking for next?",
    keywords: ["next", "looking for", "open to", "opportunit", "hiring", "relocat", "remote", "notice", "available", "product manager", "apm"],
    answer: "Backend or full-stack Software Engineer roles, and I'd love a shot at Associate Product Manager too, since my work tends to be structured and well-researched. Happy to relocate anywhere, especially for a team with a unique product. My notice period is 60 days.",
    button: true,
  },
  {
    question: "Side projects?",
    keywords: ["project", "side", "ease", "pay", "build", "github", "react native"],
    answer: "Ease-Pay: an offline payments app for rural India. Built with React Native and Node.js, it adds an encryption layer on top of a payments app so payment data can travel over message connectivity, no internet needed. Code is on GitHub at hahaharsh1/SIH.",
    button: true,
  },
  {
    question: "Any awards?",
    keywords: ["award", "hackathon", "prize", "fintech", "compet"],
    answer: "I led my team to win the UPI Fintech Hackathon at Global Fintech Fest 2023, took home a ₹1 lakh prize and presented the winning prototype at the event.",
    button: true,
  },
  {
    question: "Where did you study?",
    keywords: ["study", "college", "degree", "education", "university", "vidyalankar", "cgpa", "grade"],
    answer: "B.E. in Computer Engineering at Vidyalankar Institute of Technology, Wadala, Mumbai, 2020 to 2024. Finished with an 8.92 CGPA. I only got into coding in my final year, but I've always loved building things.",
    button: true,
  },
  {
    question: "What are you like to work with?",
    keywords: ["like to work", "personality", "describe yourself", "about you", "who are you", "team player", "pressure", "strength"],
    answer: "Calm under pressure, easy to talk to and always up for helping. Friends call me the life of the party and, more usefully for you, very reliable.",
    button: true,
  },
  {
    question: "Coffee or tea?",
    keywords: ["coffee", "tea", "flat white"],
    answer: "Coffee, and strong. A flat white is my go-to. This was never a real question.",
    button: true,
  },
  {
    question: "Favourite movies and books?",
    keywords: ["movie", "film", "book", "read", "murakami", "author", "novel"],
    answer: "Movies: La La Land, In the Mood for Love and Gangs of Wasseypur. Books: anything by Murakami, plus Pride and Prejudice and Normal People.",
    button: false,
  },
  {
    question: "Do you follow sports?",
    keywords: ["sport", "f1", "formula", "cricket", "basketball", "nba", "kohli", "verstappen", "curry"],
    answer: "F1, cricket and basketball. Virat Kohli, Max Verstappen and Steph Curry are my guys, and I backed all three when they were still underdogs.",
    button: false,
  },
  {
    question: "Do you travel?",
    keywords: ["travel", "trip", "visit", "been to", "mountain", "himachal", "rajasthan", "uttarakhand"],
    answer: "Love it. Mussoorie, Landour, Dehradun and Haridwar in Uttarakhand, Manali and Dharamshala in Himachal, and a solo trip to Udaipur and Jaipur.",
    button: false,
  },
  {
    question: "Favourite food?",
    keywords: ["food", "eat", "biryani", "dish", "dessert", "kebab", "cuisine", "hungry"],
    answer: "Biryani and sandwiches, my mom's chicken, and every dessert ever made. The best thing I've eaten is mutton kebabs at one spot in Delhi, and I go back every single trip.",
    button: false,
  },
  {
    question: "Languages you speak?",
    keywords: ["speak", "hindi", "marathi", "english", "where are you from", "hometown", "grow up"],
    answer: "Born and based in Mumbai. I speak English, Hindi and Marathi.",
    button: false,
  },
  {
    question: "How do I reach you?",
    keywords: ["contact", "reach", "email", "phone", "call", "linkedin", "talk", "salary", "compensation", "ctc", "package"],
    answer: "Email is best: harshashoknaik@gmail.com, especially for things like compensation. You can also call +91 81041 34052 or find me on LinkedIn.",
    button: true,
  },
];
