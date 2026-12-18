class Solution(object):
    def runningSum(self, nums):
        """
        :type nums: List[int]
        :rtype: List[int]
        """
        temp = 0

        for i in range(len(nums)):
            temp += nums[i]
            nums[i] = temp
        
        return nums

