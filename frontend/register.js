
const form= document.querySelector("form");

form.addEventListener("submit", async function(event){
    event.preventDefault();
    const username = document.getElementById("username").value;
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;


    const userData = {
        username:username,
        email:email,
        password:password
        
    };



    const respose = await fetch("http://127.0.0.1:8000/creater", {
        method:"POST",
        headers:{
            "Content-Type":"application/json"

        },
        body: JSON.stringify(userData)

    });


    const data =await respose.json();
    console.log(data)
    if(respose.ok){
        alert("user registertion is sucessfull");
        window.location.href="login.html"
    }
    else{
        alert(data.detail || "registration falid")
        
    }



    
});