// chat_widget.js
// The floating "Library Assistant" chat shown on student pages.
//   - quick-question buttons (what books, programming books, review a book, explain this page)
//   - "Share this page": sends the text of the current page so the assistant can see it
//   - every "Book ID 1234" in an answer becomes a link to Request Book
// The conversation is kept in this browser tab (sessionStorage) and sent to /assistant/chat.

(function () {
    const STORAGE_KEY = "library_assistant_chat";
    let messages = JSON.parse(sessionStorage.getItem(STORAGE_KEY) || "[]");
    let sharePage = false;  // true while the "Share this page" button is switched on

    // ---------- Build the widget ----------
    const button = document.createElement("button");
    button.className = "chat-toggle";
    button.title = "Library Assistant";
    button.textContent = "💬";

    const panel = document.createElement("div");
    panel.className = "chat-panel";
    panel.innerHTML = `
        <div class="chat-header">
            <div>
                <div class="chat-title">📚 Library Assistant</div>
                <div class="chat-subtitle">Find books, get reviews, ask about this page</div>
            </div>
            <div class="chat-header-buttons">
                <button class="chat-clear" title="Clear chat">🗑</button>
                <button class="chat-expand" title="Bigger / smaller">⤢</button>
                <button class="chat-close" title="Close">✕</button>
            </div>
        </div>
        <div class="chat-messages"></div>
        <div class="chat-chips">
            <button data-ask="What kinds of books does the library have?">📚 What books do you have?</button>
            <button data-ask="Recommend good books for learning programming.">💻 Programming books</button>
            <button data-fill="Give me a review of ">⭐ Review a book</button>
            <button data-page="Explain this page to me. What can I do here?">📄 Explain this page</button>
        </div>
        <div class="chat-share-note">📄 This page will be shared with your next question</div>
        <form class="chat-form">
            <button type="button" class="chat-share" title="Share this page with the assistant">📄</button>
            <input type="text" class="chat-input" maxlength="2000"
                   placeholder="Ask about books, topics, authors..." autocomplete="off">
            <button type="submit" class="chat-send">Send</button>
        </form>`;

    document.body.appendChild(button);
    document.body.appendChild(panel);

    const list = panel.querySelector(".chat-messages");
    const form = panel.querySelector(".chat-form");
    const input = panel.querySelector(".chat-input");
    const send = panel.querySelector(".chat-send");
    const shareButton = panel.querySelector(".chat-share");

    // ---------- Show messages ----------

    // Turn "Book ID 1234" into a link to the Request Book page.
    // Text is added with createTextNode, so an answer can never inject HTML.
    function addTextWithBookLinks(element, text) {
        // An ID must contain a digit (e.g. 10028, NOID-12), so "Book ID of" is not a link
        const pattern = /Book ID:?\s*([A-Za-z-]*\d[A-Za-z0-9-]*)/g;
        let last = 0;
        let match;
        while ((match = pattern.exec(text)) !== null) {
            element.appendChild(document.createTextNode(text.slice(last, match.index)));
            const link = document.createElement("a");
            link.href = "/student/request?book_id=" + encodeURIComponent(match[1]);
            link.textContent = "Book ID " + match[1];
            link.title = "Request this book";
            element.appendChild(link);
            last = pattern.lastIndex;
        }
        element.appendChild(document.createTextNode(text.slice(last)));
    }

    function addBubble(role, text, sharedTitle) {
        const bubble = document.createElement("div");
        bubble.className = "chat-bubble " + role;
        if (role === "assistant") {
            addTextWithBookLinks(bubble, text);
        } else {
            bubble.textContent = text;
        }
        if (sharedTitle) {
            const note = document.createElement("div");
            note.className = "chat-shared-label";
            note.textContent = "📄 shared: " + sharedTitle;
            bubble.appendChild(note);
        }
        list.appendChild(bubble);
        list.scrollTop = list.scrollHeight;
        return bubble;
    }

    function addTypingDots() {
        const bubble = document.createElement("div");
        bubble.className = "chat-bubble assistant chat-typing";
        bubble.innerHTML = "<span></span><span></span><span></span>";
        list.appendChild(bubble);
        list.scrollTop = list.scrollHeight;
        return bubble;
    }

    function showAll() {
        list.innerHTML = "";
        addBubble("assistant", "Hi! I'm the library assistant. I can find books on any topic, " +
            "tell you what a book is about, give a quick review, or explain the page you are on " +
            "(click 📄 to share it). Try a button below!");
        messages.forEach(m => addBubble(m.role, m.content, m.shared));
    }

    function setSharePage(on) {
        sharePage = on;
        shareButton.classList.toggle("active", on);
        panel.classList.toggle("sharing", on);
    }

    // ---------- Send a question ----------
    async function ask(question) {
        question = question.trim();
        if (!question) return;

        // Text of the page (only the main content, not the chat itself)
        let pageText = "";
        let sharedTitle = "";
        if (sharePage) {
            const main = document.querySelector("main");
            pageText = "Page: " + document.title + "\n" + (main ? main.innerText : document.body.innerText);
            sharedTitle = document.title;
            setSharePage(false);  // share once, then switch off
        }

        input.value = "";
        send.disabled = true;
        messages.push({ role: "user", content: question, shared: sharedTitle });
        addBubble("user", question, sharedTitle);
        const typing = addTypingDots();

        let reply;
        try {
            const response = await fetch("/assistant/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    messages: messages.map(m => ({ role: m.role, content: m.content })),
                    page: pageText,
                }),
            });
            reply = (await response.json()).reply;
        } catch (error) {
            reply = "Sorry, I couldn't connect. Please try again.";
        }

        typing.remove();
        messages.push({ role: "assistant", content: reply });
        addBubble("assistant", reply);
        sessionStorage.setItem(STORAGE_KEY, JSON.stringify(messages));
        send.disabled = false;
        input.focus();
    }

    // ---------- Buttons ----------
    button.addEventListener("click", function () {
        panel.classList.toggle("open");
        if (panel.classList.contains("open")) input.focus();
    });
    panel.querySelector(".chat-close").addEventListener("click", function () {
        panel.classList.remove("open");
    });
    panel.querySelector(".chat-expand").addEventListener("click", function () {
        panel.classList.toggle("big");
    });
    panel.querySelector(".chat-clear").addEventListener("click", function () {
        messages = [];
        sessionStorage.removeItem(STORAGE_KEY);
        showAll();
    });
    shareButton.addEventListener("click", function () {
        setSharePage(!sharePage);
        input.focus();
    });

    // Quick-question buttons
    panel.querySelectorAll(".chat-chips button").forEach(function (chip) {
        chip.addEventListener("click", function () {
            if (chip.dataset.fill) {          // put text in the box, student finishes it
                input.value = chip.dataset.fill;
                input.focus();
            } else if (chip.dataset.page) {   // share this page and ask
                setSharePage(true);
                ask(chip.dataset.page);
            } else {
                ask(chip.dataset.ask);
            }
        });
    });

    form.addEventListener("submit", function (event) {
        event.preventDefault();
        ask(input.value);
    });

    showAll();
})();
