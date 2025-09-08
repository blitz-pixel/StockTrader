function checkPasswordStrength() {
    const passwordInput = document.getElementById('password');
    const passwordError = document.getElementById('passwordError');
    const password = passwordInput.value;

    const regex = /^(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&-_'*()])[A-Za-z\d!@#$%^&-_'*()]{8,26}$/;

    if (!regex.test(password)) {
        passwordInput.classList.add('is-invalid');
        passwordError.style.display = 'block';
        return false;
    } else {
        passwordInput.classList.remove('is-invalid');
        passwordError.style.display = 'none';
        return true;
    }
}
function checkPasswordMatch() {
const passwordInput = document.getElementById('password');
const CpasswordInput = document.getElementById('Cpassword');
const CpasswordError = document.getElementById('CpasswordError');

if (passwordInput.value !== CpasswordInput.value) {
    CpasswordInput.classList.add('is-invalid');
    CpasswordError.style.display = 'block';
    return false;
} else {
    CpasswordInput.classList.remove('is-invalid');
    CpasswordError.style.display = 'none';
    return true;
}
}