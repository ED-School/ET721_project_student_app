function validatePassword(){
    const password = document.querySelector('input[name="password"]').value
    if (password.length < 6){
        alert("Password must be at least 6+ characters")
        return false
    }

    return true
}
// load tasks from the server and display them in the list
function loadtasks(){
    const list = document.querySelector("#taskList");
    if (!list) return;

    const progress = document.querySelector("#taskProgress");
    const progressBar = document.querySelector("#taskProgressBar");

    fetch("/get_tasks")
        .then(response => {
            if (!response.ok) throw new Error("Unable to load tasks")
            return response.json()
        })
        .then(tasks => {
            list.innerHTML = "";

            const completedCount = tasks.filter(task => Boolean(task.completed)).length;
            if (progress) {
                progress.textContent = `${completedCount} of ${tasks.length} tasks complete`;
            }
            if (progressBar) {
                progressBar.max = Math.max(tasks.length, 1);
                progressBar.value = completedCount;
            }

            tasks.forEach(task => {
                const li = document.createElement("li");
                li.classList.add("task_item");

                const checkbox = document.createElement("input");
                checkbox.type = "checkbox";
                checkbox.checked = Boolean(task.completed);
                checkbox.setAttribute("aria-label", `Mark ${task.task} as complete`);
                const taskLabel = document.createElement("span");
                taskLabel.textContent = task.task;
                taskLabel.classList.toggle("task_completed", checkbox.checked);
                checkbox.addEventListener("change", () => {
                    checkbox.disabled = true;
                    fetch("/complete_task", {
                        method: "POST",
                        headers: {"Content-Type": "application/json"},
                        body: JSON.stringify({id: task.id, completed: checkbox.checked})
                    })
                        .then(response => {
                            if (!response.ok) throw new Error("Unable to update task")
                            return response.json()
                        })
                        .then(() => loadtasks())
                        .catch(error => {
                            console.error(error);
                            checkbox.checked = Boolean(task.completed);
                            checkbox.disabled = false;
                            taskLabel.classList.toggle("task_completed", checkbox.checked);
                        });
                });
                li.appendChild(checkbox);
                li.appendChild(taskLabel);

                const btn = document.createElement("button");
                btn.innerHTML = "&#10060;";
                btn.classList.add("btndeletetask");
                btn.onclick = () => {
                    fetch("/delete_task", {
                        method: "POST",
                        headers: {"Content-Type":"application/json"},
                        body: JSON.stringify({id: task.id})
                    })
                    .then(() => loadtasks());
                };
                li.appendChild(btn);
                list.appendChild(li);
            });
        })
        .catch(error => {
            console.error(error);
            if (progress) progress.textContent = "Unable to load task progress.";
        });
}

window.onload = loadtasks;

// add a new task to the server and reload the task list
function addtask(){
    const inputtask = document.querySelector("#taskinput")
    const task = inputtask.value.trim()

    if (task === "") return;

    fetch("/add_task", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({task:task})
    })
    .then(()=>{
        inputtask.value = ""
        loadtasks()
    })
}

// image upload preview and submission
const uploadForm = document.querySelector('#uploadForm')
const imageInput = document.querySelector('#imageInput')
const previewContainer = document.querySelector('#previewContainer')
const imagePreview = document.querySelector('#imagePreview')

if (imageInput && previewContainer && imagePreview) {
    let previewUrl = null
    imageInput.addEventListener('change', function() {
        if (previewUrl) {
            URL.revokeObjectURL(previewUrl)
            previewUrl = null
        }

        const file = imageInput.files[0]
        if (!file || !['image/png', 'image/jpeg', 'image/gif'].includes(file.type)) {
            imagePreview.removeAttribute('src')
            previewContainer.hidden = true
            return
        }

        previewUrl = URL.createObjectURL(file)
        imagePreview.src = previewUrl
        previewContainer.hidden = false
    })
}

// handle form submission for image upload
if (uploadForm) {
    uploadForm.addEventListener('submit', function(e) {
        e.preventDefault()

        const message = document.querySelector('#message')

        if (!imageInput.files.length) {
            message.style.color = 'red'
            message.textContent = 'Please select an image'
            return
        }

        const formData = new FormData()
        formData.append('image', imageInput.files[0])

        fetch('/upload', {
            method: 'POST',
            body: formData
        })
            .then(response => response.json().then(data => ({ response, data })))
            .then(({ response, data }) => {
                if (response.ok && data.message) {
                    message.textContent = data.message
                    message.style.color = 'green'

                    setTimeout(() => {
                        location.reload()
                    }, 1000)
                } else {
                    message.textContent = data.error || 'Upload Failed!'
                    message.style.color = 'red'
                }
            })
            .catch(error => {
                console.error('Error', error)
                message.textContent = 'Upload Failed!'
                message.style.color = 'red'
            })
    })
}

// handle image deletion
function deleteimage(id){
    fetch(`/delete/${id}`, {
        method: 'DELETE'
    })
    .then(response => response.json().then(data => ({ response, data })))
    .then(({ response, data }) => {
        if(response.ok && data.message) {
            document.querySelector(`#image-${id}`).remove()
        }
        else{
            alert(data.error || "Delete Failed")
        }
    })
    .catch(error => {
        console.error("Error", error)
        alert("Delete Failed!")
    })
}