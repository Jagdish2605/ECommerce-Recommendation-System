const productDetails =
    document.getElementById("productDetails");

const recommendationsContainer =
    document.getElementById("recommendationsContainer");

const params =
    new URLSearchParams(window.location.search);

const productId =
    params.get("id");


async function loadProduct() {

    if (!productId) {

        productDetails.innerHTML =
            "<p>Product ID not found.</p>";

        return;
    }

    try {

        const response = await fetch(
            `http://127.0.0.1:5000/api/product/${productId}`
        );

        const product = await response.json();

        if (!response.ok) {

            productDetails.innerHTML =
                `<p>${product.message}</p>`;

            return;
        }

        productDetails.innerHTML = `

            <div class="product-details-image">

                <img
                    src="../${product.image_url}"
                    alt="${product.product_name}"
                >

            </div>

            <div class="product-details-info">

                <h1>
                    ${product.product_name}
                </h1>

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
                onclick="placeOrder(${product.product_id}, ${product.price})"
            >
                Buy Now
            </button>

            </div>

        `;

        loadRecommendations();

    } catch (error) {

        console.error(
            "Error loading product:",
            error
        );

        productDetails.innerHTML =
            "<p>Unable to load product.</p>";
    }
}


async function loadRecommendations() {

    try {

        const storedUser =
            localStorage.getItem("user");

        let url =
            `http://127.0.0.1:5000/api/recommend/${productId}`;

        if (storedUser) {

            const user =
                JSON.parse(storedUser);

            url += `?user_id=${user.user_id}`;
        }

        const response =
            await fetch(url);

        const data =
            await response.json();

        recommendationsContainer.innerHTML = "";

        if (
            !response.ok ||
            !data.recommendations ||
            data.recommendations.length === 0
        ) {

            recommendationsContainer.innerHTML =
                "<p>No recommendations available.</p>";

            return;
        }

        const recommendations =
            data.recommendations;

        recommendations.forEach(product => {

            const productCard =
                document.createElement("div");

            productCard.className =
                "product-card";

            productCard.innerHTML = `

                <div class="product-info">

                    <h3>
                        ${product.product_name}
                    </h3>

                    <p class="brand">
                        ${product.brand}
                    </p>

                    <p>
                        Category:
                        ${product.category_id}
                    </p>

                    <p>
                        Similarity:
                        ${product.similarity_score}
                    </p>

                    <p>
                        Recommendation Score:
                        ${product.final_score}
                    </p>

                    <button
                        class="view-product"
                        onclick="viewRecommendedProduct(${product.product_id})"
                    >
                        View Product
                    </button>

                </div>

            `;

            recommendationsContainer.appendChild(
                productCard
            );

        });

    } catch (error) {

        console.error(
            "Error loading recommendations:",
            error
        );

        recommendationsContainer.innerHTML =
            "<p>Unable to load recommendations.</p>";
    }
}

function viewRecommendedProduct(productId) {

    window.location.href =
        `product-details.html?id=${productId}`;
}


loadProduct();

async function placeOrder(productId, price) {

    const storedUser =
        localStorage.getItem("user");

    if (!storedUser) {

        alert("Please login before placing an order.");

        window.location.href = "login.html";

        return;
    }

    const user =
        JSON.parse(storedUser);

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/orders",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    user_id: user.user_id,
                    total_amount: price
                })
            }
        );

        const data =
            await response.json();

        if (!response.ok) {

            alert(data.message);

            return;
        }

        alert(
            `Order placed successfully! Order ID: ${data.order_id}`
        );

    } catch (error) {

        console.error(
            "Order error:",
            error
        );

        alert(
            "Unable to place order."
        );
    }
}