class Solution {
    public int maxFrequency(int[] nums, int k, int numOperations) {
        int max = 0;
        for(int i : nums) max= Math.max(max, i);
        int[] count = new int[max+k];
        for(int i: nums) count[i]+= 1;
        for(int i=1;i<count.length;i++) count[i]+=count[i-1];
        int ans =0;
        for(int i =0;i<count.length;i++){
            int left = i-k>=0? count[i-k]: 0;
            int right = i+k< count.length? count[i+k]: count[count.length-1];
            ans = Math.max(ans, Math.max(right-left, numOperations));
        }
        return ans;
    }
}
