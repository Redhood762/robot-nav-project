function startNavigation() {

    const navButtons = document.querySelectorAll(".nav-btn");
    const pages = document.querySelectorAll(".page");

    navButtons.forEach(button => {

        button.addEventListener("click", () => {

            navButtons.forEach(btn => btn.classList.remove("active"));
            pages.forEach(page => page.classList.remove("active-page"));

            button.classList.add("active");

            const selectedPage = document.getElementById(button.dataset.page);

            if (selectedPage) {
                selectedPage.classList.add("active-page");
            }

        });

    });

}