const loginForm = document.getElementById("loginForm");

loginForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const email =
        document.getElementById("email").value.trim();

    const password =
        document.getElementById("password").value;

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/login",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    email: email,
                    password: password
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {

            alert(data.message);

            return;
        }

        alert("Login successful!");

        console.log("Logged-in user:", data.user);

        localStorage.setItem(
            "user",
            JSON.stringify(data.user)
        );

        window.location.href = "../index.html";

    } catch (error) {

        console.error("Login error:", error);

        alert("Unable to connect to the server.");
    }

});