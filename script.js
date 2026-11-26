function sendMessage() {

    let input = document.getElementById("user-input");
    let chatBox = document.getElementById("chat-box");

    let question = input.value.toLowerCase().trim();

    if (question === "") {
        alert("Please enter a question!");
        return;
    }

    // Display user question
    let userMessage = document.createElement("div");
    userMessage.className = "user-message";
    userMessage.textContent = input.value;

    chatBox.appendChild(userMessage);

    // Prepare chatbot answer
    let answer = "";

    if (question.includes("what is food adulteration")) {

        answer = "Food adulteration means adding unwanted or harmful substances to food, or removing valuable ingredients, which can affect food quality and safety.";

    } 
    else if (question.includes("milk")) {

        answer = "Milk quality can be affected by substances such as added water or other adulterants. Proper laboratory testing is needed to confirm adulteration.";

    } 
    else if (question.includes("turmeric")) {

        answer = "Turmeric may be adulterated with unauthorised colouring substances. Do not judge its safety by appearance alone.";

    } 
    else if (question.includes("honey")) {

        answer = "Honey quality can be affected by the addition of sugar syrups. Laboratory testing is needed for reliable confirmation.";

    } 
    else if (question.includes("report")) {

        answer = "You can report suspected food safety violations to the Food Safety and Standards Authority of India (FSSAI) through its official channels.";

    } 
    else if (question.includes("health")) {

        answer = "Consuming contaminated or adulterated food may cause health problems. Choose reliable food sources and follow food safety practices.";

    } 
    else if (question.includes("hello") || question.includes("hi")) {

        answer = "Hello! Welcome to FoodGuard India. Ask me anything about food safety!";

    } 
    else {

        answer = "Sorry, I don't know that answer yet. Please ask me about milk, turmeric, honey, food adulteration, health or reporting.";

    }

    // Display chatbot answer
    let botMessage = document.createElement("div");
    botMessage.className = "bot-message";
    botMessage.textContent = answer;

    chatBox.appendChild(botMessage);

    // Clear input
    input.value = "";

    // Scroll to latest message
    chatBox.scrollTop = chatBox.scrollHeight;
}