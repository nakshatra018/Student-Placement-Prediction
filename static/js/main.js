// Frontend JavaScript for Student Placement Prediction System

document.addEventListener('DOMContentLoaded', function () {
    // 1. Sidebar Toggle Setup
    const sidebar = document.getElementById('sidebar');
    const sidebarCollapse = document.getElementById('sidebarCollapse');
    if (sidebar && sidebarCollapse) {
        sidebarCollapse.addEventListener('click', function () {
            sidebar.classList.toggle('active');
        });
    }

    // 2. Theme Management (Dark / Light Mode Toggle)
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = themeToggleBtn ? themeToggleBtn.querySelector('i') : null;
    
    // Check for saved theme, default to light
    const currentTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', currentTheme);
    updateThemeUI(currentTheme);

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', function () {
            let theme = document.documentElement.getAttribute('data-theme');
            let newTheme = 'light';
            
            if (theme === 'light') {
                newTheme = 'dark';
            }
            
            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeUI(newTheme);
            
            // Trigger custom event so page-specific scripts (like Chart.js) can react to theme changes
            const event = new CustomEvent('themeChanged', { detail: { theme: newTheme } });
            document.dispatchEvent(event);
        });
    }

    function updateThemeUI(theme) {
        if (!themeIcon) return;
        if (theme === 'dark') {
            themeIcon.className = 'bi bi-sun-fill';
            if (themeToggleBtn) themeToggleBtn.title = 'Switch to Light Mode';
        } else {
            themeIcon.className = 'bi bi-moon-fill';
            if (themeToggleBtn) themeToggleBtn.title = 'Switch to Dark Mode';
        }
    }

    // 3. Client-Side Input Validation
    const predictionForm = document.getElementById('predictionForm');
    if (predictionForm) {
        predictionForm.addEventListener('submit', function (event) {
            let isValid = true;
            
            // Get values
            const name = document.getElementById('name').value.trim();
            const age = parseInt(document.getElementById('age').value);
            const cgpa = parseFloat(document.getElementById('cgpa').value);
            const attendance = parseFloat(document.getElementById('attendance').value);
            const projects = parseInt(document.getElementById('projects').value);
            const internships = parseInt(document.getElementById('internships').value);
            const communication = parseInt(document.getElementById('communication').value);
            const aptitude = parseInt(document.getElementById('aptitude').value);
            const technical = parseInt(document.getElementById('technical').value);
            
            // Clear prior validations
            document.querySelectorAll('.invalid-feedback').forEach(el => el.style.display = 'none');
            document.querySelectorAll('.form-control, .form-select').forEach(el => el.classList.remove('is-invalid'));

            // Checkers
            if (name === '') {
                showError('name', 'Name is required');
                isValid = false;
            }
            
            if (isNaN(age) || age < 18 || age > 35) {
                showError('age', 'Age must be between 18 and 35');
                isValid = false;
            }
            
            if (isNaN(cgpa) || cgpa < 0 || cgpa > 10.0) {
                showError('cgpa', 'CGPA must be between 0.0 and 10.0');
                isValid = false;
            }
            
            if (isNaN(attendance) || attendance < 0 || attendance > 100.0) {
                showError('attendance', 'Attendance must be between 0.0% and 100.0%');
                isValid = false;
            }
            
            if (isNaN(projects) || projects < 0 || projects > 10) {
                showError('projects', 'Number of projects must be between 0 and 10');
                isValid = false;
            }
            
            if (isNaN(internships) || internships < 0 || internships > 10) {
                showError('internships', 'Number of internships must be between 0 and 10');
                isValid = false;
            }
            
            if (isNaN(communication) || communication < 1 || communication > 10) {
                showError('communication', 'Communication rating must be between 1 and 10');
                isValid = false;
            }
            
            if (isNaN(aptitude) || aptitude < 0 || aptitude > 100) {
                showError('aptitude', 'Aptitude score must be between 0 and 100');
                isValid = false;
            }
            
            if (isNaN(technical) || technical < 1 || technical > 10) {
                showError('technical', 'Technical rating must be between 1 and 10');
                isValid = false;
            }
            
            if (!isValid) {
                event.preventDefault();
                event.stopPropagation();
            }
        });
    }

    function showError(fieldId, message) {
        const field = document.getElementById(fieldId);
        if (field) {
            field.classList.add('is-invalid');
            let feedback = field.nextElementSibling;
            if (feedback && feedback.classList.contains('invalid-feedback')) {
                feedback.innerText = message;
                feedback.style.display = 'block';
            }
        }
    }
});
