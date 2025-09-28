# Sui Digging Contract Interaction Script

This script allows you to interact with a Sui smart contract that implements a "digging" function. It can call the `dig` function multiple times using multiple wallets with multithreading support.

## Features

- ✅ Multiple wallet support
- ✅ Multithreading for concurrent operations
- ✅ Configurable parameters via JSON file
- ✅ Comprehensive logging
- ✅ Error handling and retry logic
- ✅ Results tracking and statistics
- ✅ Command-line argument support

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Wallets

Create a `wallets.json` file with your wallet information:

```json
[
  {
    "private_key": "your_private_key_1_here",
    "address": "your_wallet_address_1_here",
    "name": "Wallet 1"
  },
  {
    "private_key": "your_private_key_2_here", 
    "address": "your_wallet_address_2_here",
    "name": "Wallet 2"
  }
]
```

**⚠️ Security Note:** Never commit your private keys to version control. Add `wallets.json` to your `.gitignore` file.

### 3. Configure Contract Parameters

Edit `config.json` to match your contract:

```json
{
  "contract": {
    "package_id": "0xfc1922ae0f9021550924b4b353bb595ec3e78a72a4fe6da351dd9af376dd1614",
    "module_name": "dig",
    "function_name": "dig",
    "shared_object_1": "0xedaa…d858",
    "shared_object_2": "0x0000…0008",
    "initial_shared_version_1": 613628106,
    "initial_shared_version_2": 326168368
  },
  "operations": {
    "total_operations": 10,
    "max_workers": 3,
    "delay_between_ops": 2.0
  },
  "network": {
    "rpc_url": "https://fullnode.mainnet.sui.io:443"
  }
}
```

## Usage

### Basic Usage

```bash
python sui_dig_script_enhanced.py
```

### Advanced Usage with Command Line Arguments

```bash
# Use custom configuration file
python sui_dig_script_enhanced.py --config my_config.json

# Override number of operations
python sui_dig_script_enhanced.py --operations 50

# Override number of workers (threads)
python sui_dig_script_enhanced.py --workers 5

# Override delay between operations
python sui_dig_script_enhanced.py --delay 1.5

# Use custom wallet file
python sui_dig_script_enhanced.py --wallets my_wallets.json

# Combine multiple options
python sui_dig_script_enhanced.py --operations 100 --workers 8 --delay 1.0
```

## Configuration Options

### Contract Configuration
- `package_id`: The Sui package ID of your contract
- `module_name`: The module name containing the dig function
- `function_name`: The function name to call (usually "dig")
- `shared_object_1/2`: The shared object IDs required by the contract
- `initial_shared_version_1/2`: The initial shared versions of the objects

### Operation Configuration
- `total_operations`: Total number of dig operations to perform
- `max_workers`: Number of concurrent threads
- `delay_between_ops`: Delay between operations in seconds

### Network Configuration
- `rpc_url`: Sui RPC endpoint (mainnet/testnet/devnet)

## Output Files

The script generates several output files:

- `dig_results.json`: Detailed results of all operations
- `sui_dig_operations.log`: Log file with operation details
- Console output: Real-time progress and summary statistics

## Example Output

```
=== Digging Operations Summary ===
Total operations: 10
Successful: 9
Failed: 1
Success rate: 90.00%

=== Per Wallet Statistics ===
0x1234...abcd: 5/5 successful (100.00%)
0x5678...efgh: 4/5 successful (80.00%)
```

## Error Handling

The script includes comprehensive error handling:

- Network connection issues
- Invalid transaction parameters
- Insufficient gas fees
- Contract errors
- Wallet authentication issues

Failed operations are logged with detailed error messages and included in the results summary.

## Multithreading

The script uses Python's `ThreadPoolExecutor` for concurrent operations:

- Operations are distributed evenly across wallets
- Configurable number of worker threads
- Built-in delays to prevent rate limiting
- Thread-safe logging and result collection

## Security Considerations

1. **Private Keys**: Never expose private keys in code or logs
2. **Network Security**: Use HTTPS RPC endpoints
3. **Rate Limiting**: Adjust delays to avoid being rate-limited
4. **Gas Fees**: Ensure wallets have sufficient SUI for gas fees
5. **Testing**: Test on testnet before mainnet

## Troubleshooting

### Common Issues

1. **"Sui SDK not found"**
   ```bash
   pip install sui-sdk
   ```

2. **"No wallets configured"**
   - Check that `wallets.json` exists and has valid JSON
   - Verify private keys and addresses are correct

3. **"Transaction failed"**
   - Check wallet balances for gas fees
   - Verify contract parameters are correct
   - Check network connectivity

4. **"Invalid package ID"**
   - Verify the package ID in your configuration
   - Ensure the contract is deployed and accessible

### Debug Mode

For detailed debugging, modify the logging level in the script:

```python
logging.basicConfig(level=logging.DEBUG, ...)
```

## Contributing

Feel free to submit issues and enhancement requests!

## License

This script is provided as-is for educational and development purposes.
