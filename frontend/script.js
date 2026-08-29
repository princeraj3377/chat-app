const form = document.querySelector("form");
form.addEventListener("submit", async function(event){
    event.preventDefault();


    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;

    const fromData = new URLSearchParams();
    fromData.append("username",username);
    fromData.append("password",password);


    try {
        const response = await fetch("http://127.0.0.1:8000/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded"
            },
            body: fromData
        });
        const data = await response.json();
        console.log(data);

        if (response.ok) {
            localStorage.setItem("access_token", data.access_token);
            window.location.href = "./index.html";
        } else {
            console.log("Login failed:", data);
            alert(data.detail || "Login failed");
        }
    } catch (error) {
        console.error("Login request failed:", error);
        alert("Backend server se connection nahi ho saka.");
    }
    // window.location.href ="index.html";

});