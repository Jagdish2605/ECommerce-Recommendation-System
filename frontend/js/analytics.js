async function loadAnalytics() {

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/api/analytics/search"
        );

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.message ||
                "Unable to load analytics"
            );

        }

        document.getElementById(
            "totalSearches"
        ).textContent =
            data.total_searches;


        if (data.most_searched) {

            document.getElementById(
                "mostSearched"
            ).textContent =
                data.most_searched.keyword;

            document.getElementById(
                "topSearchCount"
            ).textContent =
                data.most_searched.search_count;

        } else {

            document.getElementById(
                "mostSearched"
            ).textContent =
                "No data";

            document.getElementById(
                "topSearchCount"
            ).textContent =
                "0";

        }


        const table =
            document.getElementById(
                "analyticsTable"
            );

        table.innerHTML = "";


        data.analytics.forEach(
            item => {

                const row =
                    document.createElement(
                        "tr"
                    );

                row.innerHTML = `

                    <td>
                        ${item.keyword}
                    </td>

                    <td>
                        ${item.search_count}
                    </td>

                `;

                table.appendChild(row);

            }
        );


        createSearchChart(
            data.analytics
        );


    } catch (error) {

        console.error(
            "Analytics error:",
            error
        );

        document.getElementById(
            "totalSearches"
        ).textContent =
            "Error";

        document.getElementById(
            "mostSearched"
        ).textContent =
            "Error";

        document.getElementById(
            "topSearchCount"
        ).textContent =
            "Error";

        document.getElementById(
            "analyticsTable"
        ).innerHTML = `

            <tr>

                <td colspan="2">
                    Unable to load analytics.
                </td>

            </tr>

        `;

        document.getElementById(
            "searchChart"
        ).innerHTML =
            "<p>Unable to load chart.</p>";

    }

}


function createSearchChart(
    analytics
) {

    const chart =
        document.getElementById(
            "searchChart"
        );

    chart.innerHTML = "";


    if (
        !analytics ||
        analytics.length === 0
    ) {

        chart.innerHTML =
            "<p>No search data available.</p>";

        return;

    }


    const maxCount =
        Math.max(
            ...analytics.map(
                item => item.search_count
            )
        );


    analytics.forEach(
        item => {

            const barContainer =
                document.createElement(
                    "div"
                );

            barContainer.className =
                "chart-item";


            const label =
                document.createElement(
                    "div"
                );

            label.className =
                "chart-label";

            label.textContent =
                item.keyword;


            const barWrapper =
                document.createElement(
                    "div"
                );

            barWrapper.className =
                "chart-bar-wrapper";


            const bar =
                document.createElement(
                    "div"
                );

            bar.className =
                "chart-bar";


            const width =
                maxCount > 0
                    ? (
                        item.search_count /
                        maxCount
                    ) * 100
                    : 0;


            bar.style.width =
                `${width}%`;


            const count =
                document.createElement(
                    "span"
                );

            count.className =
                "chart-count";

            count.textContent =
                item.search_count;


            barWrapper.appendChild(
                bar
            );

            barWrapper.appendChild(
                count
            );


            barContainer.appendChild(
                label
            );

            barContainer.appendChild(
                barWrapper
            );


            chart.appendChild(
                barContainer
            );

        }
    );

}


loadAnalytics();