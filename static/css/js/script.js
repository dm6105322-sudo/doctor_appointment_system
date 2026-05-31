function toggleSidebar() {

    var sidebar = document.querySelector(".sidebar");

    if (sidebar.classList.contains("hide")) {

        sidebar.classList.remove("hide");

    } else {

        sidebar.classList.add("hide");

    }

}

function fakePayment() {

    alert("Payment Successful");

}