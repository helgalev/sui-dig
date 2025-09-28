#!/usr/bin/env python3
"""
Enhanced Sui Digging Contract Interaction Script
Calls the dig function multiple times with multiple wallets
Supports configuration file loading and advanced features
"""

import asyncio
import json
import time
import random
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
from dataclasses import dataclass
import argparse
import os

# Sui SDK imports
try:
    from sui_sdk import SuiClient, SyncTransactionBlock
    from sui_sdk.sui_types import SuiAddress
    from sui_sdk.sui_config import SuiConfig
except ImportError:
    print("Sui SDK not found. Installing...")
    import subprocess
    subprocess.check_call(["pip", "install", "sui-sdk"])
    from sui_sdk import SuiClient, SyncTransactionBlock
    from sui_sdk.sui_types import SuiAddress
    from sui_sdk.sui_config import SuiConfig

@dataclass
class WalletConfig:
    """Wallet configuration"""
    private_key: str
    address: str
    name: str = ""

@dataclass
class ContractConfig:
    """Contract configuration"""
    package_id: str
    module_name: str
    function_name: str
    shared_object_1: str
    shared_object_2: str
    initial_shared_version_1: int
    initial_shared_version_2: int

@dataclass
class OperationConfig:
    """Operation configuration"""
    total_operations: int
    max_workers: int
    delay_between_ops: float

class SuiDiggerEnhanced:
    """Enhanced Sui digging operations with configuration file support"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.config = self.load_config()
        
        # Setup logging
        self.setup_logging()
        
        # Initialize client and data structures
        self.client = SuiClient(self.config['network']['rpc_url'])
        self.wallets: List[WalletConfig] = []
        self.results: List[Dict] = []
        
        # Load contract config
        self.contract_config = ContractConfig(**self.config['contract'])
        
    def load_config(self) -> Dict:
        """Load configuration from file"""
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Config file {self.config_file} not found. Using default configuration.")
            return self.get_default_config()
        except json.JSONDecodeError:
            print(f"Invalid JSON in {self.config_file}. Using default configuration.")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict:
        """Get default configuration"""
        return {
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
            },
            "files": {
                "wallet_file": "wallets.json",
                "results_file": "dig_results.json",
                "log_file": "sui_dig_operations.log"
            }
        }
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_file = self.config['files']['log_file']
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def add_wallet(self, private_key: str, address: str, name: str = ""):
        """Add a wallet for digging operations"""
        wallet = WalletConfig(private_key=private_key, address=address, name=name)
        self.wallets.append(wallet)
        self.logger.info(f"Added wallet: {address} ({name})")
        
    def load_wallets_from_file(self, file_path: str = None):
        """Load wallets from a JSON file"""
        if file_path is None:
            file_path = self.config['files']['wallet_file']
            
        try:
            with open(file_path, 'r') as f:
                wallet_data = json.load(f)
                
            for wallet_info in wallet_data:
                self.add_wallet(
                    private_key=wallet_info['private_key'],
                    address=wallet_info['address'],
                    name=wallet_info.get('name', '')
                )
        except FileNotFoundError:
            self.logger.error(f"Wallet file {file_path} not found")
        except json.JSONDecodeError:
            self.logger.error(f"Invalid JSON format in {file_path}")
            
    def create_dig_transaction(self, wallet: WalletConfig) -> SyncTransactionBlock:
        """Create a dig transaction for a specific wallet"""
        try:
            # Create transaction block
            tx_block = SyncTransactionBlock(self.client)
            
            # Add the dig function call
            tx_block.move_call(
                target=f"{self.contract_config.package_id}::{self.contract_config.module_name}::{self.contract_config.function_name}",
                arguments=[
                    tx_block.shared_object_ref(
                        object_id=self.contract_config.shared_object_1,
                        initial_shared_version=self.contract_config.initial_shared_version_1,
                        mutable=True
                    ),
                    tx_block.shared_object_ref(
                        object_id=self.contract_config.shared_object_2,
                        initial_shared_version=self.contract_config.initial_shared_version_2,
                        mutable=False
                    )
                ]
            )
            
            return tx_block
            
        except Exception as e:
            self.logger.error(f"Error creating transaction for wallet {wallet.address}: {e}")
            return None
    
    def execute_dig_operation(self, wallet: WalletConfig, operation_id: int) -> Dict:
        """Execute a single dig operation"""
        result = {
            'wallet_address': wallet.address,
            'wallet_name': wallet.name,
            'operation_id': operation_id,
            'success': False,
            'tx_hash': None,
            'error': None,
            'timestamp': time.time()
        }
        
        try:
            # Create transaction
            tx_block = self.create_dig_transaction(wallet)
            if not tx_block:
                result['error'] = "Failed to create transaction"
                return result
            
            # Sign and execute transaction
            tx_block.signer_block(wallet.private_key)
            tx_response = tx_block.execute()
            
            if tx_response.is_ok():
                result['success'] = True
                result['tx_hash'] = tx_response.digest
                self.logger.info(f"Dig operation {operation_id} successful for {wallet.address}: {tx_response.digest}")
            else:
                result['error'] = f"Transaction failed: {tx_response.error}"
                self.logger.error(f"Dig operation {operation_id} failed for {wallet.address}: {tx_response.error}")
                
        except Exception as e:
            result['error'] = str(e)
            self.logger.error(f"Exception in dig operation {operation_id} for {wallet.address}: {e}")
            
        return result
    
    def execute_multiple_digs(self, total_operations: int = None, max_workers: int = None, delay_between_ops: float = None):
        """Execute multiple dig operations with multithreading"""
        # Use config values if not provided
        if total_operations is None:
            total_operations = self.config['operations']['total_operations']
        if max_workers is None:
            max_workers = self.config['operations']['max_workers']
        if delay_between_ops is None:
            delay_between_ops = self.config['operations']['delay_between_ops']
            
        self.logger.info(f"Starting {total_operations} dig operations with {len(self.wallets)} wallets")
        
        # Distribute operations across wallets
        operations_per_wallet = total_operations // len(self.wallets)
        remaining_operations = total_operations % len(self.wallets)
        
        operation_queue = []
        operation_id = 0
        
        for i, wallet in enumerate(self.wallets):
            wallet_operations = operations_per_wallet + (1 if i < remaining_operations else 0)
            for _ in range(wallet_operations):
                operation_queue.append((wallet, operation_id))
                operation_id += 1
        
        # Execute operations with multithreading
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all operations
            future_to_operation = {
                executor.submit(self.execute_dig_operation, wallet, op_id): (wallet, op_id)
                for wallet, op_id in operation_queue
            }
            
            # Process completed operations
            for future in as_completed(future_to_operation):
                wallet, op_id = future_to_operation[future]
                try:
                    result = future.result()
                    self.results.append(result)
                    
                    # Add delay between operations
                    time.sleep(delay_between_ops)
                    
                except Exception as e:
                    self.logger.error(f"Operation {op_id} for {wallet.address} generated an exception: {e}")
                    self.results.append({
                        'wallet_address': wallet.address,
                        'wallet_name': wallet.name,
                        'operation_id': op_id,
                        'success': False,
                        'error': str(e),
                        'timestamp': time.time()
                    })
    
    def save_results(self, filename: str = None):
        """Save operation results to file"""
        if filename is None:
            filename = self.config['files']['results_file']
            
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2)
        self.logger.info(f"Results saved to {filename}")
    
    def print_summary(self):
        """Print operation summary"""
        successful_ops = sum(1 for r in self.results if r['success'])
        failed_ops = len(self.results) - successful_ops
        
        print(f"\n=== Digging Operations Summary ===")
        print(f"Total operations: {len(self.results)}")
        print(f"Successful: {successful_ops}")
        print(f"Failed: {failed_ops}")
        print(f"Success rate: {(successful_ops/len(self.results)*100):.2f}%")
        
        # Group by wallet
        wallet_stats = {}
        for result in self.results:
            wallet = result['wallet_address']
            if wallet not in wallet_stats:
                wallet_stats[wallet] = {'success': 0, 'failed': 0}
            
            if result['success']:
                wallet_stats[wallet]['success'] += 1
            else:
                wallet_stats[wallet]['failed'] += 1
        
        print(f"\n=== Per Wallet Statistics ===")
        for wallet, stats in wallet_stats.items():
            total = stats['success'] + stats['failed']
            success_rate = (stats['success']/total*100) if total > 0 else 0
            print(f"{wallet}: {stats['success']}/{total} successful ({success_rate:.2f}%)")
    
    def validate_setup(self) -> bool:
        """Validate the setup before running operations"""
        if not self.wallets:
            self.logger.error("No wallets configured. Please add wallets first.")
            return False
            
        if not self.contract_config.package_id or not self.contract_config.package_id.startswith("0x"):
            self.logger.error("Invalid package ID in configuration.")
            return False
            
        return True

def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(description="Sui Digging Contract Interaction Script")
    parser.add_argument("--config", default="config.json", help="Configuration file path")
    parser.add_argument("--wallets", help="Wallet file path (overrides config)")
    parser.add_argument("--operations", type=int, help="Number of operations (overrides config)")
    parser.add_argument("--workers", type=int, help="Number of workers (overrides config)")
    parser.add_argument("--delay", type=float, help="Delay between operations (overrides config)")
    
    args = parser.parse_args()
    
    # Initialize digger
    digger = SuiDiggerEnhanced(args.config)
    
    # Load wallets
    wallet_file = args.wallets if args.wallets else None
    digger.load_wallets_from_file(wallet_file)
    
    # Validate setup
    if not digger.validate_setup():
        return
    
    # Execute operations with optional overrides
    digger.execute_multiple_digs(
        total_operations=args.operations,
        max_workers=args.workers,
        delay_between_ops=args.delay
    )
    
    # Save results and print summary
    digger.save_results()
    digger.print_summary()

if __name__ == "__main__":
    main()
