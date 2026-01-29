const data = document.currentScript.dataset;
const xAxis = data.xAxis;
const arrXAxis = xAxis.split(', ');
let arrDates = arrXAxis.map(date => new Date(date));
const yAxis = data.yAxis;
const plotsData = JSON.parse(yAxis.replace(/'/g, '"'));
const currency = data.currency;

// Create single array of dates for x-axis
const dates = [];
const daysToShow = arrXAxis.length;

for (let i = 0; i < daysToShow; i++) {
    dates.push(moment().add(i, 'days').startOf('day'));
}

// Define colors for different plots
const colors = ['#36A2EB', '#FF6384', '#4BC0C0', '#FFCE56', '#9966FF'];

let balance_ctx = document.getElementById('balance_chart');
let balance_data = {
    labels: dates,
    datasets: plotsData.map((plot, index) => ({
        label: plot.account,  // Use the account name from the dictionary
        data: plot.list_balance.slice(0, daysToShow),  // Use the list_balance from the dictionary
        borderColor: colors[index % colors.length],
        fill: false
    }))
};


let balance_options = {
    responsive: true,
    title: {
        display: false
    },
    legend: {
        display: true
    },
    tooltips: {
        callbacks: {
            label: function(tooltipItem, data) {
                return parseInt(tooltipItem.value).toLocaleString("en-GB", {
                    style: "currency",
                    currency: currency
                });
            }
        }
    },
    scales: {
        yAxes: [{
            ticks: {
                callback: function(value, index, values) {
                    return value.toLocaleString("en-GB", {
                        style: "currency",
                        currency: currency
                    });
                }
            }
        }],
        xAxes: [{
            type: 'time',
            gridLines: {
                display: true
            },
            time: {
                displayFormat: 'DD MMM YY',
                tooltipFormat: 'DD MMM YY',
                minUnit: 'month'
            }
        }]
    }
};

let chart = new Chart(balance_ctx, {
    type: "line",
    data: balance_data,
    options: balance_options
});