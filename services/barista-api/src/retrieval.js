const stopWords = new Set("the a an and or in on of to is was were did does do how what which who when why about bert his her my me he it this that 2026".split(" "));

/** Normalize common English terms for small-corpus lexical retrieval. */
export function terms(text) {
    return new Set(text.toLowerCase().match(/[a-z0-9]+/g)?.filter(word => !stopWords.has(word)) ?? []);
}

/** Rank real public records; favor title matches over body-only matches. */
export function retrieve(documents, question, previousQuestions = []) {
    const query = terms([question, ...previousQuestions].join(" "));
    const score = document => {
        const title = terms(document.title);
        const body = terms(document.text);
        return [...query].reduce((total, word) => {
            const variants = [word, word.replace(/s$/, ""), word + "s"];
            return total + (variants.some(value => title.has(value)) ? 5 : 0)
                + (variants.some(value => body.has(value)) ? 1 : 0);
        }, 0);
    };
    return documents.map(document => ({ document, score: score(document) }))
        .filter(item => item.score > 0)
        .sort((a, b) => b.score - a.score)
        .slice(0, 7)
        .map(({ document }) => ({ ...document, text: document.text.slice(0, 2200) }));
}
