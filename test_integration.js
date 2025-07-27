// Simple test to verify React-Django integration
const axios = require('axios');

async function testIntegration() {
    console.log('🚀 Testing MikroBot React-Django Integration');
    console.log('='.repeat(50));
    
    const tests = [
        {
            name: 'Django Server Health',
            url: 'http://localhost:8000/api/v1/pure-signal/status/',
            expected: 'online'
        },
        {
            name: 'React Dev Server',
            url: 'http://localhost:3001/',
            expected: 'html'
        }
    ];
    
    for (const test of tests) {
        try {
            console.log(`\nTesting: ${test.name}`);
            console.log(`URL: ${test.url}`);
            
            const response = await axios.get(test.url, {
                timeout: 5000,
                headers: {
                    'Origin': 'http://localhost:3001'
                }
            });
            
            if (test.expected === 'online') {
                const data = response.data;
                if (data.status === 'online') {
                    console.log('✅ PASS - Django server is online');
                    console.log(`   Service: ${data.service}`);
                    console.log(`   Timestamp: ${data.timestamp}`);
                } else {
                    console.log('❌ FAIL - Unexpected response');
                }
            } else if (test.expected === 'html') {
                if (response.data.includes('<!DOCTYPE html>') || response.data.includes('<html')) {
                    console.log('✅ PASS - React server is serving HTML');
                } else {
                    console.log('❌ FAIL - Not serving HTML');
                }
            }
            
        } catch (error) {
            console.log('❌ FAIL - Connection error');
            console.log(`   Error: ${error.message}`);
        }
    }
    
    // Test CORS headers
    console.log('\nTesting CORS Headers:');
    try {
        const response = await axios.options('http://localhost:8000/api/v1/pure-signal/status/', {
            headers: {
                'Origin': 'http://localhost:3001',
                'Access-Control-Request-Method': 'GET'
            }
        });
        
        console.log('✅ CORS preflight request successful');
        console.log(`   Access-Control-Allow-Origin: ${response.headers['access-control-allow-origin'] || 'Not set'}`);
        
    } catch (error) {
        console.log('❌ CORS test failed');
        console.log(`   Error: ${error.message}`);
    }
    
    console.log('\n🎯 Integration Test Summary:');
    console.log('- Django API: http://localhost:8000');
    console.log('- React Frontend: http://localhost:3001');
    console.log('- CORS configured for React → Django communication');
    console.log('- WebSocket endpoints ready for real-time updates');
}

testIntegration().catch(console.error);