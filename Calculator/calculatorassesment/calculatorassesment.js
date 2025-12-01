// lets create a calculator 
// we need an empty array to store our calculations
let history = [];

// this function will add a calculation to the history
function addToHistory(x, y, operator, result){
    // object to hold our data
    let record = {
        input1 : x,
        input2 : y,
        operator : operator,
        result : result
    };
    history.push(record);
}

// function add
function add(x, y) {
    let result = x + y;
    addToHistory(x, y, "+", result);
    return result;
}

//function subtract
function subtract(x, y) {
    let result = x - y;
    addToHistory(x, y, "-", result);
    return result;
}

// function multiply
function multiply(x, y) {
    let result = x * y;
    addToHistory(x, y, "*", result);
    return result;
}

// function division
function divide(x, y) {
    let result = x / y;
    addToHistory(x, y, "/", result);
    return result;
}

// function to display history
function displayHistory() {
    if (history.length == 0) {
        console.log("NOTHING TO SHOW YET, DO SOME MATH!!");
        return;
    }

    console.log("Calculation History");
    for (let i = 0; i < history.length; i++) {
        let item = history[i];
        console.log(`${i + 1}. ${item.operator} ${item.input1} ${item.input2} = ${item.result}`);
    }
    
}

console.log(add(5, 3));
console.log(subtract(5, 1));
console.log(multiply(7, 8));
console.log(divide(12, 4));

displayHistory();