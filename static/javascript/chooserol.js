document.addEventListener("DOMContentLoaded", function () {

    const role = document.getElementById("role_user");
    const skillBox = document.getElementById("skillBox");
    const companyBox = document.getElementById("companyBox");

    function updateUI() {
        if (role.value === "company") {
            companyBox.style.display = "block";
            skillBox.style.display = "none";
        } else {
            companyBox.style.display = "none";
            skillBox.style.display = "block";
        }
    }

    role.addEventListener("change", updateUI);

    updateUI();
});