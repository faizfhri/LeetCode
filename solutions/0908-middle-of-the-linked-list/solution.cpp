/**
 * Definition for singly-linked list.
 * struct ListNode {
 *     int val;
 *     ListNode *next;
 *     ListNode() : val(0), next(nullptr) {}
 *     ListNode(int x) : val(x), next(nullptr) {}
 *     ListNode(int x, ListNode *next) : val(x), next(next) {}
 * };
 */
class Solution {
public:
    ListNode* middleNode(ListNode* head) {
        ListNode* twoStep = head;
        ListNode* oneStep = head;

        while(twoStep != nullptr && twoStep->next != nullptr) {
            oneStep = oneStep->next;
            twoStep = twoStep->next->next;
        }

        return oneStep;
    }
};
