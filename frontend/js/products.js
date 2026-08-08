async function loadProducts() {
    try {
        const response = await fetch(
            "http://127.0.0.1:5000/api/products"
        );

        const products = await response.json();

        if (!response.ok) {
            throw new Error("Unable to load products");
        }

        const container =
            document.getElementById("productsContainer");

        container.innerHTML = "";

        products.forEach(product => {

            const card = document.createElement("div");

            card.className = "product-card";

            card.innerHTML = `
                <img
                    src="../${product.image_url}"
                    alt="${product.product_name}"
                >

                <h3>
                    ${product.product_name}
                </h3>

                <p>
                    ${product.brand}
                </p>

                <p>
                    ₹${product.price}
                </p>

                <a href="product-details.html?id=${product.product_id}">
                    View Product
                </a>
            `;

            container.appendChild(card);
        });

    } catch (error) {
        console.error("Products error:", error);

        document.getElementById(
            "productsContainer"
        ).innerHTML = `
            <p>Unable to load products.</p>
        `;
    }
}

loadProducts();