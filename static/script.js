// Get modal elements
const modal = document.getElementById('promptModal');
const coffeeIcon = document.getElementById('coffeeIcon');
const closeBtn = document.querySelector('.close');
const promptForm = document.getElementById('promptForm');
const userPromptInput = document.getElementById('userPrompt');
const responseDiv = document.getElementById('response');

// Conversation history storage
let conversationHistory = [];
let currentConversationContext = '';

// Open modal when coffee cup is clicked
coffeeIcon.addEventListener('click', function() {
    modal.style.display = 'block';
    userPromptInput.focus();
});

// Close modal when close button is clicked
closeBtn.addEventListener('click', function() {
    modal.style.display = 'none';
    responseDiv.classList.remove('show');
    // Keep history but clear display on close
});

// Close modal when clicking outside of it
window.addEventListener('click', function(event) {
    if (event.target == modal) {
        modal.style.display = 'none';
        responseDiv.classList.remove('show');
    }
});

// Handle form submission
promptForm.addEventListener('submit', function(e) {
    e.preventDefault();

    const prompt = userPromptInput.value.trim();

    if (!prompt) {
        responseDiv.innerHTML += '<div style="background: #ff6b6b; color: white; padding: 10px; border-radius: 8px; margin-top: 10px;">❌ Bitte schreib etwas!</div>';
        responseDiv.classList.add('show');
        return;
    }

    // Add user message to history
    conversationHistory.push({
        role: 'user',
        content: prompt
    });

    // Display user message immediately with user styling
    const userMessageDiv = `<div style="background: #8B6F47; color: #f4e4c1; padding: 12px; border-radius: 8px; margin-top: 10px; text-align: right; margin-left: 40px;">${prompt}</div>`;
    responseDiv.innerHTML += userMessageDiv;

    // Show loading message
    const loadingMsg = '<div style="background: #d4a574; color: #1a1410; padding: 12px; border-radius: 8px; margin-top: 8px; text-align: left; margin-right: 40px; font-style: italic;">⏳ Caffy denkt nach...</div>';
    responseDiv.innerHTML += loadingMsg;
    responseDiv.classList.add('show');

    // Build conversation context from history
    let conversationContext = '';
    if (conversationHistory.length > 1) {
        conversationContext = 'Bisherige Konversation:\n';
        for (let i = 0; i < conversationHistory.length - 1; i++) {
            const msg = conversationHistory[i];
            conversationContext += `${msg.role === 'user' ? 'Benutzer' : 'Caffy'}: ${msg.content}\n`;
        }
        conversationContext += '\nNeue Frage: ';
    }

    // Send request to server with full context
    fetch('/ask', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            prompt: prompt,
            conversation_context: conversationContext
        })
    })
    .then(response => response.json())
    .then(data => {
        // Remove loading message
        const loadingDivs = responseDiv.querySelectorAll('div');
        if (loadingDivs.length > 0) {
            const lastDiv = loadingDivs[loadingDivs.length - 1];
            if (lastDiv.textContent.includes('⏳')) {
                lastDiv.remove();
            }
        }

        if (data.success) {
            let response = data.response;

            // Add line breaks before numbered list items (1., 2., 3., etc)
            response = response.replace(/([^\n])(^\d+\.|(?<=\n)\d+\.)/gm, '$1\n$2');

            // Add line breaks before "Zusammenfassung"
            response = response.replace(/([^\n])(Zusammenfassung)/gi, '$1\n$2');

            // Convert URLs to clickable hyperlinks
            response = response.replace(/(https?:\/\/[^\s<>&"()]+)/g, '<a href="$1" target="_blank" style="color: #6F4E37; font-weight: bold; text-decoration: underline;">$1</a>');

            // Convert line breaks to <br> for HTML display
            response = response.replace(/\n/g, '<br>');

            // Add assistant message to history
            conversationHistory.push({
                role: 'assistant',
                content: response
            });

            // Display response with Caffy styling (left-aligned, light background)
            const formattedResponse = `<div style="background: #f4e4c1; color: #1a1410; padding: 12px; border-radius: 8px; margin-top: 8px; text-align: left; margin-right: 40px;">☕ Caffy: ${response}</div>`;
            responseDiv.innerHTML += formattedResponse;
        } else {
            const errorDiv = `<div style="background: #ff6b6b; color: white; padding: 12px; border-radius: 8px; margin-top: 8px;">❌ ${data.error || 'Etwas ist schiefgelaufen!'}</div>`;
            responseDiv.innerHTML += errorDiv;
        }
        responseDiv.classList.add('show');
    })
    .catch(error => {
        console.error('Error:', error);
        // Remove loading message
        const loadingDivs = responseDiv.querySelectorAll('div');
        if (loadingDivs.length > 0) {
            const lastDiv = loadingDivs[loadingDivs.length - 1];
            if (lastDiv.textContent.includes('⏳')) {
                lastDiv.remove();
            }
        }
        const errorDiv = '<div style="background: #ff6b6b; color: white; padding: 12px; border-radius: 8px; margin-top: 8px;">❌ Verbindungsfehler!</div>';
        responseDiv.innerHTML += errorDiv;
        responseDiv.classList.add('show');
    });

    // Clear input
    userPromptInput.value = '';
});

// Add keyboard shortcut to close (ESC key)
document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape') {
        modal.style.display = 'none';
        responseDiv.classList.remove('show');
        responseDiv.innerHTML = '';
    }
});
