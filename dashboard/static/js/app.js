// StatTrack Dashboard JavaScript

// Get guild ID from URL or use default
const GUILD_ID = new URLSearchParams(window.location.search).get('guild_id') || '123456789';

// API Base URL
const API_BASE = '/';

// Format seconds to hours/minutes
function formatTime(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    if (hours > 0) {
        return `${hours}h ${minutes}m`;
    }
    return `${minutes}m`;
}

// Format number with commas
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

// Load dashboard data
async function loadDashboard() {
    try {
        // Load guild stats
        const guildResponse = await fetch(`${API_BASE}guild/${GUILD_ID}`);
        const guildData = await guildResponse.json();
        
        // Update stats
        document.getElementById('total-messages').textContent = formatNumber(guildData.total_messages || 0);
        document.getElementById('voice-time').textContent = formatTime(guildData.total_voice_seconds || 0);
        document.getElementById('active-users').textContent = guildData.top_users ? guildData.top_users.length : 0;
        
        // Load leaderboard
        const lbResponse = await fetch(`${API_BASE}leaderboard/${GUILD_ID}`);
        const lbData = await lbResponse.json();
        
        const lbTable = document.getElementById('leaderboard').querySelector('tbody');
        if (lbData.leaderboard && lbData.leaderboard.length > 0) {
            lbTable.innerHTML = lbData.leaderboard.map((user, index) => `
                <tr>
                    <td>${index + 1}</td>
                    <td>User ${user.user_id}</td>
                    <td>${formatNumber(user.messages)}</td>
                </tr>
            `).join('');
        } else {
            lbTable.innerHTML = '<tr><td colspan="3">No data yet</td></tr>';
        }
        
        // Load channel stats
        const chResponse = await fetch(`${API_BASE}channels/${GUILD_ID}`);
        const chData = await chResponse.json();
        
        const chTable = document.getElementById('channels').querySelector('tbody');
        if (chData.channels && chData.channels.length > 0) {
            chTable.innerHTML = chData.channels.slice(0, 10).map(channel => `
                <tr>
                    <td>#channel-${channel.channel_id}</td>
                    <td>${formatNumber(channel.messages)}</td>
                </tr>
            `).join('');
        } else {
            chTable.innerHTML = '<tr><td colspan="2">No data yet</td></tr>';
        }
        
        // Initialize chart
        initChart(guildData);
        
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// Initialize activity chart
function initChart(data) {
    const ctx = document.getElementById('activityChart').getContext('2d');
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Messages',
                data: [12, 19, 3, 5, 2, 3, 10],
                borderColor: '#00d4ff',
                backgroundColor: 'rgba(0, 212, 255, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    labels: { color: '#fff' }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255, 255, 255, 0.1)' },
                    ticks: { color: '#888' }
                },
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.1)' },
                    ticks: { color: '#888' }
                }
            }
        }
    });
}

// Load data on page load
document.addEventListener('DOMContentLoaded', loadDashboard);
