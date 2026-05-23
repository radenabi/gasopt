// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

// Example: Unoptimized contract with many gas-inefficient patterns
// This contract is designed to trigger GasOpt detection patterns

contract UnoptimizedToken {
    // Issue: should be immutable (only set in constructor)
    address public owner;
    string public name;  // Issue: could be bytes32 for short names
    uint256 public totalSupply;
    
    // Issue: struct not packed optimally
    struct UserInfo {
        uint256 balance;       // 32 bytes
        bool isVerified;       // 1 byte
        uint256 lastUpdate;    // 32 bytes — should be after isVerified
        address referrer;      // 20 bytes — should be after isVerified
    }
    
    mapping(address => UserInfo) public users;
    mapping(address => uint256) public allowances;
    
    // Issue: require with string messages
    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner can call this");
        _;
    }
    
    constructor(string memory _name, uint256 _totalSupply) {
        // Issue: memory should be calldata for external constructor
        owner = msg.sender;
        name = _name;
        totalSupply = _totalSupply;
    }
    
    // Issue: memory should be calldata for external function
    function transfer(address to, uint256 amount, string memory memo) external returns (bool) {
        // Issue: require with string
        require(amount > 0, "Amount must be greater than zero");
        require(users[msg.sender].balance >= amount, "Insufficient balance");
        
        // Issue: redundant SLOAD — users[msg.sender].balance read twice
        users[msg.sender].balance -= amount;
        users[to].balance += amount;
        
        // Issue: > 0 should be != 0
        if (memo.length > 0) {
            // do something with memo
        }
        
        return true;
    }
    
    function batchTransfer(
        address[] memory recipients,  // Issue: should be calldata
        uint256[] memory amounts       // Issue: should be calldata
    ) external {
        // Issue: array length not cached
        for (uint256 i = 0; i < recipients.length; i++) {
            // Issue: i++ should be ++i, and unchecked
            require(amounts[i] > 0, "Invalid amount");
            users[recipients[i]].balance += amounts[i];
        }
    }
    
    function verifyUsers(address[] memory addresses) external onlyOwner {
        // Issue: array length not cached, i++ not unchecked
        for (uint256 i = 0; i < addresses.length; i++) {
            users[addresses[i]].isVerified = true;
            users[addresses[i]].lastUpdate = block.timestamp;
        }
    }
    
    // Issue: short-circuit could be reordered
    function isEligible(address user) public view returns (bool) {
        return users[user].isVerified && users[user].balance > 0;
    }
    
    // Issue: redundant storage reads
    function getUserSummary(address user) external view returns (
        uint256 balance,
        bool verified,
        uint256 lastUpdate
    ) {
        balance = users[user].balance;
        verified = users[user].isVerified;
        lastUpdate = users[user].lastUpdate;
        // 3 separate storage reads for same struct — could cache
    }
}
