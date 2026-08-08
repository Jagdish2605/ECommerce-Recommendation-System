function isLoggedIn() {
    return localStorage.getItem("user") !== null;
}
function requireLogin() {
    if (!isLoggedIn()) {
        window.location.href = "/frontend/pages/login.html";
    }
}
function logout() {
    localStorage.removeItem("user");
    window.location.href = "/frontend/pages/login.html";
}
