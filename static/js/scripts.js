// Main JavaScript file for GCampus

// Document ready function
$(document).ready(function() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));

    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(popoverTriggerEl => new bootstrap.Popover(popoverTriggerEl));

    // Auto-hide alerts after 5 seconds
    $('.alert').delay(5000).fadeOut(500);

    // Handle file input change
    $('.custom-file-input').on('change', function() {
        let fileName = $(this).val().split('\\').pop();
        $(this).next('.custom-file-label').html(fileName);
    });
});

// Attendance marking functions
function markAttendance(studentId, status) {
    $.ajax({
        url: '/records/mark-attendance/',
        type: 'POST',
        data: {
            'student_id': studentId,
            'status': status,
            'csrfmiddlewaretoken': getCsrfToken()
        },
        success: function(response) {
            updateAttendanceUI(studentId, status);
        },
        error: function(xhr, errmsg, err) {
            showError('Error marking attendance');
        }
    });
}

// Grade calculation helper
function calculateGrade(marks, totalMarks) {
    const percentage = (marks / totalMarks) * 100;
    if (percentage >= 90) return 'A';
    if (percentage >= 80) return 'B';
    if (percentage >= 70) return 'C';
    if (percentage >= 60) return 'D';
    return 'F';
}

// Chat/Messaging functions
function sendMessage(chatRoomId, message) {
    $.ajax({
        url: '/messaging/send/',
        type: 'POST',
        data: {
            'chat_room_id': chatRoomId,
            'message': message,
            'csrfmiddlewaretoken': getCsrfToken()
        },
        success: function(response) {
            appendMessage(response.message);
            scrollChatToBottom();
        },
        error: function(xhr, errmsg, err) {
            showError('Error sending message');
        }
    });
}

function loadMoreMessages(chatRoomId, before) {
    $.ajax({
        url: `/messaging/load-more/${chatRoomId}/`,
        type: 'GET',
        data: { 'before': before },
        success: function(response) {
            prependMessages(response.messages);
        }
    });
}

// File upload handler
function handleFileUpload(fileInput, progressBar) {
    const file = fileInput.files[0];
    const formData = new FormData();
    formData.append('file', file);

    $.ajax({
        url: '/upload/',
        type: 'POST',
        data: formData,
        processData: false,
        contentType: false,
        xhr: function() {
            const xhr = new window.XMLHttpRequest();
            xhr.upload.addEventListener('progress', function(e) {
                if (e.lengthComputable) {
                    const percent = (e.loaded / e.total) * 100;
                    $(progressBar).width(percent + '%');
                }
            });
            return xhr;
        },
        success: function(response) {
            showSuccess('File uploaded successfully');
        },
        error: function(xhr, errmsg, err) {
            showError('Error uploading file');
        }
    });
}

// Utility functions
function getCsrfToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]').value;
}

function showError(message) {
    const alert = `<div class="alert alert-danger alert-dismissible fade show" role="alert">
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    </div>`;
    $('.messages').append(alert);
}

function showSuccess(message) {
    const alert = `<div class="alert alert-success alert-dismissible fade show" role="alert">
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    </div>`;
    $('.messages').append(alert);
}

// Charts and analytics
function initializeCharts() {
    // Attendance chart
    const attendanceCtx = document.getElementById('attendanceChart');
    if (attendanceCtx) {
        new Chart(attendanceCtx, {
            type: 'pie',
            data: {
                labels: ['Present', 'Absent', 'Late'],
                datasets: [{
                    data: [85, 10, 5],
                    backgroundColor: ['#28a745', '#dc3545', '#ffc107']
                }]
            }
        });
    }

    // Grade distribution chart
    const gradesCtx = document.getElementById('gradesChart');
    if (gradesCtx) {
        new Chart(gradesCtx, {
            type: 'bar',
            data: {
                labels: ['A', 'B', 'C', 'D', 'F'],
                datasets: [{
                    label: 'Grade Distribution',
                    data: [30, 25, 20, 15, 10],
                    backgroundColor: '#007bff'
                }]
            }
        });
    }
}

// Real-time notifications
function initializeNotifications() {
    const notification = new Notification({
        endpoint: '/notifications/ws/',
        onMessage: function(data) {
            showNotification(data.message);
        }
    });
    notification.connect();
}

function showNotification(message) {
    const notification = `<div class="toast" role="alert">
        <div class="toast-header">
            <strong class="me-auto">GCampus</strong>
            <small>Just now</small>
            <button type="button" class="btn-close" data-bs-dismiss="toast"></button>
        </div>
        <div class="toast-body">${message}</div>
    </div>`;
    $('.toast-container').append(notification);
    $('.toast').toast('show');
}