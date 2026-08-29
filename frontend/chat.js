

const token = localStorage.getItem("access_token");
console.log("token", token);


let selectedUserId = null;
let currentUserId = null;

let socket = null;
function connectWebSocket(){
    socket = new WebSocket(
        `ws://127.0.0.1:8000/ws/${currentUserId}`
    );
    socket.onopen = function(){
        console.log("socket is connect to user",currentUserId)
    };

    socket.onmessage = function(event){
        const data = JSON.parse(event.data);
        console.log("message is recived", data);


        const message = document.getElementById("messages");
        const messageDiv = document.createElement("div");
        messageDiv.classList.add("message","received");
        messageDiv.innerHTML=`
        <p>${data.content}</p>
        <span>just now</span>
        `

        message.appendChild(messageDiv);
    };

    socket.onerror= function(error){
        console.log("sending falid beacsues of error ");

    };

    socket.onclose = function(){
        console.log("funcction is close ");
    };
    
}
const profile =document.getElementById("profile");
async function getCurrentUser(){
    const rtm =  await fetch("http://127.0.0.1:8000/me",{
        method:"GET",
        headers:{
            "Authorization":`Bearer ${token}`

        }

       
    });


    const currentUser = await rtm.json();
    currentUserId = currentUser.id;
    console.log("me ",currentUserId);

    connectWebSocket();
    profile.innerHTML=  `
        <div class="profile-avatar">${currentUser.username[0]}</div>
        <h3>${currentUser.username}</h3>
        <span>Online</span>

    `


    
}



const infodiv = document.getElementById("infodiv");
const header = document.getElementById("header");

async function getAllUser() {

   

    const respone =await fetch("http://127.0.0.1:8000/all",{
        method:"GET",
        headers:{
            "Authorization":`Bearer ${token}`
        }
    });


    const data=await respone.json();
    console.log("ALL user ",data);
    const userList = document.getElementById("userList");
    data.forEach(user => {
        const userDiv = document.createElement("div");
        userDiv.classList.add("user"); 
        userDiv.innerHTML= `
            <div class="avatar">
                ${user.username.charAt(0).toUpperCase()}

            </div>
            <div class="user-info">
                <h4>${user.username}</h4>
                <p>${user.email}</p>

            </div>
        `


        userDiv.addEventListener("click", async function(){

            selectedUserId= user.id
            console.log("user ", user.id);
            console.log("user ", user.username);
            console.log(infodiv);
            infodiv.innerHTML=`
                <div class="large-avatar">${user.username[0]}</div>

                <h2>${user.username}</h2>

                <p class="online">● Online</p>

                <div class="info-item">
                    <span>Username</span>
                    <strong>@${user.username}</strong>
                </div>

                <div class="info-item">
                    <span>Email</span>
                    <strong>${user.email}</strong>
                </div>

                <div class="info-item">
                    <span>Joined</span>
                    <strong>August 2026</strong>
                </div>

            `

            header.innerHTML= `
                <div class="avatar">${user.username[0]}</div>
                <h3>${user.username}</h3>
                <span>Online</span>



            `

            const respone = await fetch(`http://127.0.0.1:8000/chat/${user.id}`,{
                method :"POST",
                headers:{
                    "Authorization":`Bearer ${token}`

                }
            }
            );

            const message = await respone.json();
            console.log("Message",message)

            const messages = document.getElementById("messages");
            messages.innerHTML="";
            message.forEach(msg => {
                const messageDiv = document.createElement("div");
                if(msg.sender_id == currentUserId){
                    messageDiv.classList.add("message", "sent");

                }else{
                    messageDiv.classList.add("message", "received");

                }
                messageDiv.innerHTML=`
                    <p>${msg.content}</p>
                    <span>${msg.created_at}</span>
                `
                messages.appendChild(messageDiv);


            });

            

        });

        userList.appendChild(userDiv);
            
        
    });
    
}

getAllUser();
getCurrentUser();




const messageForm = document.getElementById("messageForm");
const messageInput = document.getElementById("messageInput");


messageForm.addEventListener("submit" ,async function(event){
    event.preventDefault();
    const content = messageInput.value;
    console.log(content);
    console.log(selectedUserId);

    const formData = new URLSearchParams();
    formData.append("receiver_id",selectedUserId);
    formData.append("content",content);



    const response = await fetch("http://127.0.0.1:8000/send_message",{
        method:"POST",
        headers: {
            "Authorization":`Bearer ${token}`,
            "Content-Type": "application/json"
        },


        body: JSON.stringify({ receiver_id: selectedUserId, content: content })
    });


    console.log("Status:", response.status); 
    const data = await response.json(); 
    console.log("Backend response:", data);

    if (socket && socket.readyState === WebSocket.OPEN) {

        socket.send(JSON.stringify({
            receiver_id: selectedUserId,
            content: content
        }));

    }
    if(response.ok){
        const message = document.getElementById("messages");
        const messageDiv = document.createElement("div");
        messageDiv.classList.add("message","sent");
        messageDiv.innerHTML=`
            <p>${content}</p>
            <span>just now</span>
        `;
        message.appendChild(messageDiv);
        messageInput.value="";
    }
    



});
