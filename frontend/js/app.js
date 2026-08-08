const productsContainer = document.getElementById("productsContainer");

async function loadProducts() {

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/products"
        );

        const products = await response.json();

        productsContainer.innerHTML = "";

        products.forEach(product => {

            const productCard = document.createElement("div");

            productCard.className = "product-card";

            productCard.innerHTML = `
                <div class="product-image">
                    <img
                        src="${product.image_url}"
                        alt="${product.product_name}"
                    >
                </div>

                <div class="product-info">

                    <h3>${product.product_name}</h3>

                    <p class="brand">
                        ${product.brand}
                    </p>

                    <p class="price">
                        ₹${product.price}
                    </p>

                    <p class="description">
                        ${product.description}
                    </p>

                    <p class="stock">
                        ${product.stock} items available
                    </p>

                    <button
                        class="view-product"
                        onclick="viewProduct(${product.product_id})"
                    >
                        View Product
                    </button>

                </div>
            `;

            productsContainer.appendChild(productCard);

        });

    } catch (error) {

        console.error("Error fetching products:", error);

        productsContainer.innerHTML =
            "<p>Unable to load products. Check the browser console.</p>";
    }
}

async function searchProducts() {

    const searchInput = document.getElementById("searchInput");

    if (!searchInput) {
        return;
    }

    const query = searchInput.value.trim();

    if (query === "") {
        loadProducts();
        return;
    }
    const storedUser = localStorage.getItem("user");

if (storedUser) {

    const user = JSON.parse(storedUser);

    try {

        await fetch(
            "http://127.0.0.1:5000/api/search-history",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    user_id: user.user_id,
                    keyword: query
                })
            }
        );

    } catch (error) {

        console.error(
            "Error saving search history:",
            error
        );
    }
}

    try {

        const response = await fetch(
            `http://127.0.0.1:5000/api/search?query=${encodeURIComponent(query)}`
        );

        const products = await response.json();

        productsContainer.innerHTML = "";

        if (products.length === 0) {

            productsContainer.innerHTML =
                "<p>No products found.</p>";

            return;
        }

        products.forEach(product => {

            const productCard = document.createElement("div");

            productCard.className = "product-card";

            productCard.innerHTML = `
                <div class="product-image">
                    <img
                        src="${product.image_url}"
                        alt="${product.product_name}"
                    >
                </div>

                <div class="product-info">

                    <h3>${product.product_name}</h3>

                    <p class="brand">
                        ${product.brand}
                    </p>

                    <p class="price">
                        ₹${product.price}
                    </p>

                    <p class="description">
                        ${product.description}
                    </p>

                    <p class="stock">
                        ${product.stock} items available
                    </p>

                    <button
                        class="view-product"
                        onclick="viewProduct(${product.product_id})"
                    >
                        View Product
                    </button>

                </div>
            `;

            productsContainer.appendChild(productCard);

        });

    } catch (error) {

        console.error("Search error:", error);

        productsContainer.innerHTML =
            "<p>Unable to search products.</p>";
    }
}


function viewProduct(productId) {

    window.location.href =
        `pages/product-details.html?id=${productId}`;
}


if (productsContainer) {
    loadProducts();
}

const searchButton = document.getElementById("searchButton");

if (searchButton) {
    searchButton.addEventListener("click", searchProducts);
}