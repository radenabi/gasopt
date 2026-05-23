// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract TestContract {
    address public owner;
    uint256 public totalSupply;
    
    constructor() {
        owner = msg.sender;
        totalSupply = 1000000;
    }
    
    function transfer(address to, uint256 amount, string memory memo) external returns (bool) {
        require(amount > 0, "Invalid amount");
        require(to != address(0), "Zero address");
        return true;
    }
}
