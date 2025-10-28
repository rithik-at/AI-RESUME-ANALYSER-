document.addEventListener('DOMContentLoaded', function() {
    // Get all feature items
    const featureItems = document.querySelectorAll('.feature-item');
    
    // Add click event listener to each feature item
    featureItems.forEach(item => {
        item.addEventListener('click', function() {
            // Toggle active class
            this.classList.toggle('active');
            
            // Get the feature name from the heading
            const featureName = this.querySelector('h4').textContent;
            const featureDescription = this.querySelector('p').textContent;
            
            // Show feature details in a more elegant way
            showFeatureModal(featureName, featureDescription);
        });
    });
    
    // Create modal elements if they don't exist
    if (!document.getElementById('featureModal')) {
        const modalHTML = `
            <div class="modal fade" id="featureModal" tabindex="-1" aria-labelledby="featureModalLabel" aria-hidden="true">
                <div class="modal-dialog">
                    <div class="modal-content">
                        <div class="modal-header bg-primary text-white">
                            <h5 class="modal-title" id="featureModalLabel">Feature Details</h5>
                            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" aria-label="Close"></button>
                        </div>
                        <div class="modal-body">
                            <h4 id="modalFeatureName"></h4>
                            <p id="modalFeatureDescription"></p>
                            <div id="modalFeatureDetails" class="mt-3"></div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-primary" data-bs-dismiss="modal">Close</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        document.body.insertAdjacentHTML('beforeend', modalHTML);
    }
    
    function showFeatureModal(name, description) {
        // Get additional details based on feature name
        const details = getFeatureDetails(name);
        
        // Set modal content
        document.getElementById('modalFeatureName').textContent = name;
        document.getElementById('modalFeatureDescription').textContent = description;
        
        // Add detailed content
        const detailsElement = document.getElementById('modalFeatureDetails');
        detailsElement.innerHTML = details;
        
        // Show the modal
        const featureModal = new bootstrap.Modal(document.getElementById('featureModal'));
        featureModal.show();
    }
    
    function getFeatureDetails(featureName) {
        // Return detailed HTML content based on feature name
        switch(featureName) {
            case 'Comprehensive Analysis':
                return `
                    <div class="card">
                        <div class="card-body">
                            <h5>What you'll get:</h5>
                            <ul>
                                <li>Detailed scoring of your resume sections</li>
                                <li>Identification of missing key elements</li>
                                <li>Content quality assessment</li>
                                <li>Formatting and structure evaluation</li>
                            </ul>
                        </div>
                    </div>
                `;
            case 'Smart Suggestions':
                return `
                    <div class="card">
                        <div class="card-body">
                            <h5>What you'll get:</h5>
                            <ul>
                                <li>Actionable improvement recommendations</li>
                                <li>Keyword optimization suggestions</li>
                                <li>Content enhancement ideas</li>
                                <li>Before/after examples</li>
                            </ul>
                        </div>
                    </div>
                `;
            case 'Industry Analysis':
                return `
                    <div class="card">
                        <div class="card-body">
                            <h5>What you'll get:</h5>
                            <ul>
                                <li>Industry-specific keyword analysis</li>
                                <li>Comparison with industry standards</li>
                                <li>Role-specific recommendations</li>
                                <li>Competitive positioning insights</li>
                            </ul>
                        </div>
                    </div>
                `;
            case 'Career Path Recommendations':
                return `
                    <div class="card">
                        <div class="card-body">
                            <h5>What you'll get:</h5>
                            <ul>
                                <li>Alternative career path suggestions</li>
                                <li>Skills gap analysis for desired roles</li>
                                <li>Growth opportunity identification</li>
                                <li>Personalized development roadmap</li>
                            </ul>
                        </div>
                    </div>
                `;
            default:
                return '<p>Click on a feature to learn more about specific capabilities.</p>';
        }
    }
});