async function sendMessage() {

    const input = document.getElementById("user-input");
    const chatBox = document.getElementById("chat-box");

    const originalQuestion = input.value.trim();
    const question = originalQuestion.toLowerCase();

    if (originalQuestion === "") {
        return;
    }

    // Display user message
    const userMessage = document.createElement("div");
    userMessage.className = "user-message";
    userMessage.textContent = originalQuestion;
    chatBox.appendChild(userMessage);

    input.value = "";

    // Create typing animation
    const botMessage = document.createElement("div");
    botMessage.className = "bot-message";

    const typing = document.createElement("span");
    typing.className = "typing-animation";
    typing.textContent = "FoodGuard is typing";

    botMessage.appendChild(typing);
    chatBox.appendChild(botMessage);

    chatBox.scrollTop = chatBox.scrollHeight;

    let answer = "";

    try {

        // Greeting
        if (/^(hello|hi|hey|good morning|good evening)[!. ]*$/i.test(question)) {

            answer = "Hello! 👋 Welcome to FoodGuard India. Ask me about food adulteration, food quality and food safety!";

        }

        // Food adulteration definition
        else if (question.includes("what is food adulteration")) {

            answer = "Food adulteration means adding unwanted or harmful substances to food, or removing valuable ingredients. It can affect food quality and safety.";

        }

        // Reporting information
        else if (question.includes("report")) {

            answer = "You can report suspected food safety violations through official FSSAI channels. Visit https://www.fssai.gov.in/ for more information.";

        }

        // Health information
        else if (question.includes("health")) {

            answer = "Consuming contaminated or adulterated food may cause health problems. Buy food from reliable sources, check packaging and expiry dates, and follow food safety practices.";

        }

        // Search all 10 food items
        else {

            const foodItems = [
                { words: ["milk"], name: "Milk" },
                { words: ["turmeric"], name: "Turmeric" },
                { words: ["honey"], name: "Honey" },
                { words: ["chilli", "chili"], name: "Chilli Powder" },
                { words: ["cooking oil", "edible oil"], name: "Cooking Oil" },
                { words: ["black pepper"], name: "Black Pepper" },
                { words: ["sugar"], name: "Sugar" },
                { words: ["tea powder", "tea"], name: "Tea Powder" },
                { words: ["coffee powder", "coffee"], name: "Coffee Powder" },
                { words: ["salt"], name: "Salt" }
            ];

            const selectedFood = foodItems.find(item =>
                item.words.some(word => question.includes(word))
            );

            if (selectedFood) {

                const response = await fetch(
                    "/api/food-info/" + encodeURIComponent(selectedFood.name)
                );

                if (!response.ok) {
                    throw new Error("Food information not found");
                }

                const food = await response.json();

                answer =
                    "🥗 FoodGuard India - " + food.food_name + "\n\n" +
                    "Description: " + food.description + "\n\n" +
                    "Common Adulterants: " + food.common_adulterants + "\n\n" +
                    "Possible Warning Signs: " + food.warning_signs + "\n\n" +
                    "Health Information: " + food.health_information + "\n\n" +
                    "Safety Tips: " + food.safety_tips;

            } else {

                answer = "Sorry, I don't know that answer yet. Please ask about Milk, Turmeric, Honey, Chilli Powder, Cooking Oil, Black Pepper, Sugar, Tea Powder, Coffee Powder or Salt.";

            }
        }

    } catch (error) {

        console.error("FoodGuard chatbot error:", error);

        answer = "Sorry, I couldn't retrieve the food information. Please try again.";

    }

    // Display final answer
    botMessage.textContent = answer;

    chatBox.scrollTop = chatBox.scrollHeight;
}