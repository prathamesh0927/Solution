import java.util.*;

public class TestMaxFrequency {
    
    // Your original solution (with bug fix for array bounds)
    public static int maxFrequencyOriginal(int[] nums, int k, int numOperations) {
        if (nums.length == 0) return 0;
        
        int min = nums[0], max = nums[0];
        for (int num : nums) {
            min = Math.min(min, num);
            max = Math.max(max, num);
        }
        
        // Need to handle the full range from min-k to max+k
        int offset = Math.max(0, k - min); // Offset to handle negative indices
        int[] count = new int[max + k + offset + 1];
        
        // Count occurrences
        for (int num : nums) {
            count[num + offset]++;
        }
        
        // Create prefix sum
        for (int i = 1; i < count.length; i++) {
            count[i] += count[i - 1];
        }
        
        int ans = 0;
        for (int i = 0; i < count.length; i++) {
            int left = i - k >= 0 ? count[i - k] : 0;
            int right = i + k < count.length ? count[i + k] : count[count.length - 1];
            
            // THIS IS THE BUG: Using Math.max instead of proper calculation
            ans = Math.max(ans, Math.max(right - left, numOperations));
        }
        return ans;
    }
    
    // Corrected solution
    public static int maxFrequencyCorrected(int[] nums, int k, int numOperations) {
        Arrays.sort(nums);
        int n = nums.length;
        int maxFreq = 0;
        
        // Try each element as a potential target
        for (int i = 0; i < n; i++) {
            int target = nums[i];
            int equalCount = 0;
            int transformableCount = 0;
            
            // Count elements equal to target and those that can be transformed
            for (int j = 0; j < n; j++) {
                if (nums[j] == target) {
                    equalCount++;
                } else if (Math.abs(nums[j] - target) <= k) {
                    transformableCount++;
                }
            }
            
            // Actual frequency: existing + min(transformable, numOperations)
            int freq = equalCount + Math.min(transformableCount, numOperations);
            maxFreq = Math.max(maxFreq, freq);
        }
        
        // Also try values between elements
        for (int i = 0; i < n - 1; i++) {
            for (int target = nums[i] + 1; target < nums[i + 1]; target++) {
                int count = 0;
                for (int num : nums) {
                    if (Math.abs(num - target) <= k) {
                        count++;
                    }
                }
                maxFreq = Math.max(maxFreq, Math.min(count, numOperations));
            }
        }
        
        return maxFreq;
    }
    
    public static void main(String[] args) {
        System.out.println("=== Test Case 1: nums = [1,4,5], k = 1, numOperations = 2 ===");
        int[] nums1 = {1, 4, 5};
        System.out.println("Expected: 2");
        System.out.println("Your approach (fixed bounds): " + maxFrequencyOriginal(nums1, 1, 2));
        System.out.println("Corrected approach: " + maxFrequencyCorrected(nums1, 1, 2));
        System.out.println();
        
        System.out.println("Let's trace why your logic is wrong:");
        System.out.println("For target value 4:");
        System.out.println("  - Elements in range [3,5]: all 3 elements (1 can't reach 4)");
        System.out.println("  - Your logic: Math.max(3, 2) = 3 (WRONG!)");
        System.out.println("  - Correct: 1 element at 4 + min(1 transformable, 2 ops) = 2");
        System.out.println();
        
        System.out.println("=== Test Case 2: nums = [5,11,20,20], k = 5, numOperations = 1 ===");
        int[] nums2 = {5, 11, 20, 20};
        System.out.println("Expected: 2");
        System.out.println("Your approach (fixed bounds): " + maxFrequencyOriginal(nums2, 5, 1));
        System.out.println("Corrected approach: " + maxFrequencyCorrected(nums2, 5, 1));
        System.out.println();
        
        System.out.println("=== Test Case 3: nums = [1,1,1,1], k = 0, numOperations = 2 ===");
        int[] nums3 = {1, 1, 1, 1};
        System.out.println("Expected: 4 (all already same)");
        System.out.println("Your approach (fixed bounds): " + maxFrequencyOriginal(nums3, 0, 2));
        System.out.println("Corrected approach: " + maxFrequencyCorrected(nums3, 0, 2));
    }
}
