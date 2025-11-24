import java.util.*;
import java.io.*;

class Pair {
    int num, freq;

    Pair(int n, int f) {
        num = n;
        freq = f;
    }
}

class Solution {

    public static int solve() {

    }

    public static void main(String[] args) {

    }
}

// 3 1 1 3 4 3 5 1 2 1 6 1

// 3, 1, 4, 4, 5, 2, 6, 1, 1, 4

// nlogn

// n + n+ logn

// 5 4 3

// {[10,16],[2,8],[1,6],[7,12]]

// 1. 2 6 7 8 10 12 16

// 1 3 2 6. 5 8. 4.5 10

// {{1,2},{3,4},{5,6},{7,8}}

// {{1,2}, {2,3}, {4,5}, {5,6}, {7,8}}

// emp salary

// select avg(salary) from emp e group by e.dept

// select * from emp e where e.salary > (select avg(salary) from emp e1 where
// e1.dept = e.dept)
