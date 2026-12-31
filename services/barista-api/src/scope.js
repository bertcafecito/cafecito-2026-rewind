/** The subject expert accepts a deliberately small set of complete question forms.
 * Raw questions are never sent to Gemini, including previous turns.
 */
const aliases = {
    projects: ["what projects did bert build in 2026", "what projects did bert build", "what did bert build in 2026", "which projects did bert ship", "tell me about the projects", "projects"],
    activity: ["what was bert's most active coding month", "what were bert's coding statistics", "how many commits did bert make in 2026", "coding statistics", "coding activity"],
    languages: ["what were bert's most-used programming languages", "what programming languages did bert use in 2026", "coding dna", "programming languages"],
    lessons: ["what did bert learn about software engineering", "what were bert's technical lessons", "what did bert learn in 2026", "technical lessons"],
    milestones: ["what were bert's milestones in 2026", "what milestones did bert achieve", "what were bert's biggest accomplishments in 2026", "milestones"],
    goals: ["what are bert's goals for 2027", "what are bert's professional goals for 2027", "what are bert's 2027 goals", "2027 goals"],
    archive: ["how was cafecito 2026 rewind built", "how does the archive work", "how does the barista work", "tell me about the archive", "what is the 2026 archive", "about the archive"],
    recap: ["summarize bert's 2026", "summarize the 2026 archive", "what did bert accomplish in 2026", "year in review", "give me a 2026 recap"]
};

const followUps = new Set(["tell me more", "tell me more about that", "can you tell me more about that", "and what about that", "what about that project", "can you elaborate"]);
const greetings = new Set(["hi", "hello", "hey", "good morning", "good afternoon", "good evening"]);
const thanks = new Set(["thanks", "thank you"]);
const hours = new Set(["what are your hours", "when are you open", "what are the store hours", "when do you close"]);

/** Normalize only ordinary punctuation and spacing; the entire question must match. */
function normalize(question) {
    return question.normalize("NFKC").toLowerCase().replace(/’/g, "'")
        .replace(/[?!.,]+$/g, "").replace(/\s+/g, " ").trim();
}

/** Match a complete, known query; never match an arbitrary substring or suffix. */
function match(question, documents) {
    const text = normalize(question);
    if (greetings.has(text)) return { type: "local", answer: "Welcome! Ask about the 2026 archive's projects, coding statistics, technical lessons, milestones or professional goals." };
    if (thanks.has(text)) return { type: "local", answer: "You're welcome! Enjoy exploring the 2026 archive." };
    if (hours.has(text)) return { type: "local", answer: "The shop opens daily at 8 AM Eastern, with breaks at 10:30 AM, 1 PM and 4 PM. Evening service ends at 8 PM. See the schedule below." };
    if (followUps.has(text)) return { type: "follow-up" };
    for (const [topic, forms] of Object.entries(aliases)) {
        if (forms.includes(text)) return { type: "topic", topic };
    }
    for (const record of documents.filter(item => item.topic === "projects")) {
        const title = normalize(record.title);
        const names = [title, title.replace(/ website$/, "")];
        if (names.some(name => [name, "tell me about " + name, "what is " + name,
            "what was " + name, "how was " + name + " built",
            "tell me about the " + name + " project"].includes(text))) {
            return { type: "project", id: record.id };
        }
    }
    return { type: "refused" };
}

/** Resolve only allowlisted history, including follow-ups; a refused turn never becomes context. */
export function resolveQuestion(question, history, documents) {
    const matches = history.map(item => match(item, documents));
    if (matches.some(item => item.type === "refused")) return { type: "refused" };
    const result = match(question, documents);
    if (result.type !== "follow-up") return result;
    return matches.findLast(item => ["topic", "project"].includes(item.type)) ?? { type: "refused" };
}

/** Supply only the narrowly scoped candidate facts; no user text reaches the model. */
export function candidateFacts(intent, documents) {
    if (intent.type === "project") return documents.filter(record => record.id === intent.id);
    if (intent.type !== "topic") return [];
    if (intent.topic === "recap") {
        return documents.filter(record => ["activity", "projects", "lessons"].includes(record.topic)).slice(0, 7);
    }
    return documents.filter(record => record.topic === intent.topic).slice(0, 7);
}

export const refusal = "That's not on today's menu. I can only answer questions about the public 2026 archive's projects, coding activity, milestones, technical lessons, professional goals and architecture. I don't provide personal information or unrelated advice.";
