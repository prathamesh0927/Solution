import java.util.*;

class Solution {
    public int maxFrequency(int[] nums, int k, int numOperations) {
        // Handle edge case
        if (numOperations == 0) {
            Map<Integer, Integer> freq = new HashMap<>();
            for (int num : nums) {
                freq.put(num, freq.getOrDefault(num, 0) + 1);
            }
            return Collections.max(freq.values());
        }
        
        Arrays.sort(nums);
        int n = nums.length;
        int maxFreq = 0;
        
        // Try each possible target value
        Set<Integer> targetValues = new HashSet<>();
        for (int num : nums) {
            for (int delta = -k; delta <= k; delta++) {
                targetValues.add(num + delta);
            }
        }
        
        for (int target : targetValues) {
            int alreadyAtTarget = 0;
            int canBeTransformed = 0;
            
            for (int num : nums) {
                if (num == target) {
                    alreadyAtTarget++;
                } else if (Math.abs(num - target) <= k) {
                    canBeTransformed++;
                }
            }
            
            // We can transform at most numOperations elements
            int totalFreq = alreadyAtTarget + Math.min(canBeTransformed, numOperations);
            maxFreq = Math.max(maxFreq, totalFreq);
        }
        
        return maxFreq;
    }
    
    // Optimized solution using sliding window
    public int maxFrequencyOptimized(int[] nums, int k, int numOperations) {
        Arrays.sort(nums);
        int n = nums.length;
        int maxFreq = 0;
        
        // For each element as potential target
        for (int i = 0; i < n; i++) {
            int target = nums[i];
            
            // Count elements equal to target
            int equalCount = 1;
            int j = i + 1;
            while (j < n && nums[j] == target) {
                equalCount++;
                j++;
            }
            
            // Count elements that can be transformed to target
            int left = i - 1, right = j;
            int transformable = 0;
            
            // Elements to the left that can reach target
            while (left >= 0 && nums[i] - nums[left] <= k) {
                transformable++;
                left--;
            }
            
            // Elements to the right that can reach target  
            while (right < n && nums[right] - nums[i] <= k) {
                transformable++;
                right++;
            }
            
            // Total frequency is existing count + min(transformable, numOperations)
            int freq = equalCount + Math.min(transformable, numOperations);
            maxFreq = Math.max(maxFreq, freq);
            
            // Also consider values between consecutive elements
            if (i < n - 1) {
                // Try a value between nums[i] and nums[i+1]
                for (int targetVal = nums[i] + 1; targetVal < nums[i + 1] && targetVal <= nums[i] + k; targetVal++) {
                    int count = 0;
                    for (int num : nums) {
                        if (Math.abs(num - targetVal) <= k) {
                            count++;
                        }
                    }
                    maxFreq = Math.max(maxFreq, Math.min(count, numOperations));
                }
            }
            
            // Skip duplicate values
            while (i + 1 < n && nums[i + 1] == nums[i]) {
                i++;
            }
        }
        
        return maxFreq;
    }
    
    public static void main(String[] args) {
        Solution sol = new Solution();
        
        // Test case 1
        int[] nums1 = {1, 4, 5};
        System.out.println("Test 1: " + sol.maxFrequency(nums1, 1, 2)); // Expected: 2
        
        // Test case 2  
        int[] nums2 = {5, 11, 20, 20};
        System.out.println("Test 2: " + sol.maxFrequency(nums2, 5, 1)); // Expected: 2
    }
}
