const searchBox = document.getElementById("reportSearch");

searchBox.addEventListener("input", function () {

    const searchValue = searchBox.value.toLowerCase();

    const table = document.getElementById("reportsTable");

    const rows = table.querySelectorAll("tr");

    rows.forEach(function (row, index) {

        if (index === 0) return;

        const rowText = row.textContent.toLowerCase();

        if (rowText.includes(searchValue)) {
            row.style.display = "";
        } else {
            row.style.display = "none";
        }

    });

});