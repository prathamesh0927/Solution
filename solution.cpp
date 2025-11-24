//basic program for me to solve for interview
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

// Function to find maximum element in array
int findMax(vector<int>& arr) {
    int maxVal = arr[0];
    for(int i = 1; i < arr.size(); i++) {
        if(arr[i] > maxVal) {
            maxVal = arr[i];
        }
    }
    return maxVal;
}

// Function to reverse an array
void reverseArray(vector<int>& arr) {
    int start = 0, end = arr.size() - 1;
    while(start < end) {
        swap(arr[start], arr[end]);
        start++;
        end--;
    }
}

// Function to check if number is prime
bool isPrime(int n) {
    if(n <= 1) return false;
    if(n <= 3) return true;
    if(n % 2 == 0 || n % 3 == 0) return false;
    
    for(int i = 5; i * i <= n; i += 6) {
        if(n % i == 0 || n % (i + 2) == 0) {
            return false;
        }
    }
    return true;
}

int main() {
    cout << "Basic C++ Program for Interview Practice" << endl;
    
    // Array operations
    vector<int> numbers = {5, 2, 8, 1, 9, 3};
    cout << "\nOriginal array: ";
    for(int num : numbers) {
        cout << num << " ";
    }
    cout << endl;
    
    cout << "Maximum element: " << findMax(numbers) << endl;
    
    reverseArray(numbers);
    cout << "Reversed array: ";
    for(int num : numbers) {
        cout << num << " ";
    }
    cout << endl;
    
    // Prime number check
    int testNum = 17;
    cout << "\nIs " << testNum << " prime? " << (isPrime(testNum) ? "Yes" : "No") << endl;
    
    // Basic input/output
    cout << "\nEnter a number to check if it's prime: ";
    int userNum;
    cin >> userNum;
    cout << userNum << " is " << (isPrime(userNum) ? "prime" : "not prime") << endl;
    
    return 0;
}