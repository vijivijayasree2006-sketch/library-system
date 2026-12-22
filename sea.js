
function searchBooks() {

    // Get the value entered in the search box

    let searchText =
        document.getElementById("searchInput").value;

    // Check whether the search box is empty

    if (searchText === "") {

        alert("Please enter a book name");

        return;
    }

    // Display the searched word

    alert("You searched for: " + searchText);

}

