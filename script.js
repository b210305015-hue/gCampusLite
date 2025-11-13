document.addEventListener("DOMContentLoaded", function () {
  // === STUDENT SIGN UP ===
  const signupForm = document.getElementById("signupForm");
  const signupId = document.getElementById("signupId");

  if (signupForm && signupId) {
    signupForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const newId = signupId.value.trim();
      if (newId) {
        const registered = JSON.parse(localStorage.getItem("registeredStudents") || "[]");
        if (registered.includes(newId)) {
          alert("This Student ID is already taken. Please choose another.");
        } else {
          registered.push(newId);
          localStorage.setItem("registeredStudents", JSON.stringify(registered));
          alert("Account created successfully! You can now log in.");
          signupId.value = "";
        }
      }
    });
  }

  // === STUDENT LOGIN ===
  const loginForm = document.getElementById("loginForm");
  const loginId = document.getElementById("loginId");

  if (loginForm && loginId) {
    loginForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const id = loginId.value.trim();
      const registered = JSON.parse(localStorage.getItem("registeredStudents") || "[]");

      if (registered.includes(id)) {
        localStorage.setItem("loggedInStudentId", id);
        window.location.href = "student.html";
      } else {
        alert("Student ID not found. Please sign up first.");
      }
    });
  }

  // === STUDENT MESSAGE TO TEACHER ===
  const messageForm = document.getElementById("messageForm");
  const messageBox = document.getElementById("messageBox");
  const savedMessageDisplay = document.getElementById("savedMessage");

  if (messageForm && messageBox && savedMessageDisplay) {
    const messages = JSON.parse(localStorage.getItem("studentMessages") || "[]");
    if (messages.length > 0) {
      savedMessageDisplay.textContent = messages[messages.length - 1].text;
    }

    messageForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const message = messageBox.value.trim();
      const studentId = localStorage.getItem("loggedInStudentId");

      if (message && studentId) {
        const timestamp = new Date().toLocaleString();
        messages.push({ id: studentId, text: message, time: timestamp });
        localStorage.setItem("studentMessages", JSON.stringify(messages));
        savedMessageDisplay.textContent = message;
        alert("Message sent successfully!");
        messageBox.value = "";
      } else {
        alert("Missing message or student ID. Please log in first.");
      }
    });
  }

  // === TOGGLE STUDENT MESSAGE BOX ===
  const toggleBtn = document.getElementById("toggleMessageBtn");
  const messageSection = document.getElementById("messageSection");

  if (toggleBtn && messageSection) {
    toggleBtn.addEventListener("click", function () {
      const isVisible = messageSection.style.display === "block";
      messageSection.style.display = isVisible ? "none" : "block";
      toggleBtn.textContent = isVisible ? "✉️ Message Teacher" : "❌ Hide Message Box";
    });
  }

  // === TEACHER MESSAGE TO STUDENTS ===
  const toggleTeacherBtn = document.getElementById("toggleTeacherMsgBtn");
  const teacherMessageSection = document.getElementById("teacherMessageSection");
  const teacherMessageForm = document.getElementById("teacherMessageForm");
  const teacherMessageBox = document.getElementById("teacherMessageBox");

  if (toggleTeacherBtn && teacherMessageSection) {
    toggleTeacherBtn.addEventListener("click", function () {
      const isVisible = teacherMessageSection.style.display === "block";
      teacherMessageSection.style.display = isVisible ? "none" : "block";
      toggleTeacherBtn.textContent = isVisible ? "💬 Message Students" : "❌ Hide Message Box";
    });
  }

  if (teacherMessageForm && teacherMessageBox) {
    const allMessages = JSON.parse(localStorage.getItem("teacherMessages") || "[]");

    teacherMessageForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const msg = teacherMessageBox.value.trim();
      if (msg) {
        const timestamp = new Date().toLocaleString();
        allMessages.push({ text: msg, time: timestamp });
        localStorage.setItem("teacherMessages", JSON.stringify(allMessages));
        alert("Message sent to students!");
        teacherMessageBox.value = "";
      }
    });
  }

  // === STUDENT VIEW OF TEACHER MESSAGES WITH DELETE ===
  const showTeacherMsgBtn = document.getElementById("showTeacherMsgBtn");
  const teacherMsgDisplay = document.getElementById("teacherMsgDisplay");
  const teacherMessageContent = document.getElementById("teacherMessageContent");

  if (showTeacherMsgBtn && teacherMsgDisplay && teacherMessageContent) {
    const allTeacherMessages = JSON.parse(localStorage.getItem("teacherMessages") || "[]");
    const deletedIndexes = JSON.parse(localStorage.getItem("studentDeletedTeacherMessages") || "[]");

    function renderTeacherMessages() {
      teacherMessageContent.innerHTML = allTeacherMessages
        .map((m, i) => {
          if (deletedIndexes.includes(i)) return "";
          return `<div>
            <strong>${m.time}:</strong> ${m.text}
            <button onclick="deleteTeacherMsg(${i})">🗑️ Delete</button>
          </div>`;
        })
        .join("");
    }

    window.deleteTeacherMsg = function (index) {
      deletedIndexes.push(index);
      localStorage.setItem("studentDeletedTeacherMessages", JSON.stringify(deletedIndexes));
      renderTeacherMessages();
    };

    renderTeacherMessages();

    showTeacherMsgBtn.addEventListener("click", function () {
      const isVisible = teacherMsgDisplay.style.display === "block";
      teacherMsgDisplay.style.display = isVisible ? "none" : "block";
      showTeacherMsgBtn.textContent = isVisible ? "📨 View Message" : "❌ Hide Message";
    });
  }

  // === TEACHER VIEW OF STUDENT MESSAGES WITH DELETE ===
  const studentMessagesDisplay = document.getElementById("studentMessagesDisplay");

  if (studentMessagesDisplay) {
    const allStudentMessages = JSON.parse(localStorage.getItem("studentMessages") || "[]");
    const deletedIndexes = JSON.parse(localStorage.getItem("teacherDeletedStudentMessages") || "[]");

    function renderStudentMessages() {
      studentMessagesDisplay.innerHTML = allStudentMessages
        .map((m, i) => {
          if (deletedIndexes.includes(i)) return "";
          return `<div>
            <strong>${m.id} (${m.time}):</strong> ${m.text}
            <button onclick="deleteStudentMsg(${i})">🗑️ Delete</button>
          </div>`;
        })
        .join("");
    }

    window.deleteStudentMsg = function (index) {
      deletedIndexes.push(index);
      localStorage.setItem("teacherDeletedStudentMessages", JSON.stringify(deletedIndexes));
      renderStudentMessages();
    };

    renderStudentMessages();
  }

  // === TEACHER UPLOAD ASSIGNMENT ===
  const assignmentForm = document.getElementById("assignmentForm");
  const assignmentText = document.getElementById("assignmentText");

  if (assignmentForm && assignmentText) {
    const assignments = JSON.parse(localStorage.getItem("teacherAssignments") || "[]");

    assignmentForm.addEventListener("submit", function (e) {
      e.preventDefault();
      const text = assignmentText.value.trim();
      if (text) {
        const timestamp = new Date().toLocaleString();
        assignments.push({ text, time: timestamp });
        localStorage.setItem("teacherAssignments", JSON.stringify(assignments));
        alert("Assignment uploaded!");
        assignmentText.value = "";
      }
    });
  }

  // === STUDENT VIEW OF ASSIGNMENTS ===
  const assignmentList = document.getElementById("assignmentList");

  if (assignmentList) {
    const assignments = JSON.parse(localStorage.getItem("teacherAssignments") || "[]");

    if (assignments.length === 0) {
      assignmentList.innerHTML = "<li>No assignments uploaded yet.</li>";
    } else {
      assignmentList.innerHTML = assignments
        .map(a => `<li><strong>${a.time}:</strong> ${a.text}</li>`)
        .join("");
    }
  }

  // === LOGOUT BUTTON ===
  const logoutBtn = document.getElementById("logoutBtn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", function () {
      localStorage.removeItem("loggedInStudentId");
      window.location.href = "index.html";
    });
  }
});
